import pytest

from achievement_progress_tracker import track_achievement_progress


def test_detects_improving_progress():

    snapshots = [
        {
            "average_achievement_score": 40,
            "dimension_averages": {
                "specificity": 30,
                "measurable_impact": 20
            }
        },
        {
            "average_achievement_score": 80,
            "dimension_averages": {
                "specificity": 80,
                "measurable_impact": 75
            }
        }
    ]

    result = track_achievement_progress(snapshots)

    assert result["progress_status"] == "IMPROVING"
    assert result["score_progress"]["change"] == 40


def test_detects_declining_progress():

    snapshots = [
        {
            "average_achievement_score": 85,
            "dimension_averages": {
                "specificity": 90
            }
        },
        {
            "average_achievement_score": 50,
            "dimension_averages": {
                "specificity": 40
            }
        }
    ]

    result = track_achievement_progress(snapshots)

    assert result["progress_status"] == "DECLINING"
    assert result["declining_dimensions"] == ["specificity"]


def test_detects_stable_progress():

    snapshots = [
        {
            "average_achievement_score": 70,
            "dimension_averages": {
                "scope": 60
            }
        },
        {
            "average_achievement_score": 71,
            "dimension_averages": {
                "scope": 61
            }
        }
    ]

    result = track_achievement_progress(snapshots)

    assert result["progress_status"] == "STABLE"
    assert result["stable_dimensions"] == ["scope"]


def test_detects_improving_dimensions():

    snapshots = [
        {
            "average_achievement_score": 50,
            "dimension_averages": {
                "specificity": 40,
                "scope": 50
            }
        },
        {
            "average_achievement_score": 70,
            "dimension_averages": {
                "specificity": 80,
                "scope": 55
            }
        }
    ]

    result = track_achievement_progress(snapshots)

    assert "specificity" in result["improving_dimensions"]
    assert "scope" in result["improving_dimensions"]


def test_detects_declining_dimensions():

    snapshots = [
        {
            "average_achievement_score": 80,
            "dimension_averages": {
                "scope": 90
            }
        },
        {
            "average_achievement_score": 70,
            "dimension_averages": {
                "scope": 60
            }
        }
    ]

    result = track_achievement_progress(snapshots)

    assert "scope" in result["declining_dimensions"]


def test_calculates_dimension_score_changes():

    snapshots = [
        {
            "average_achievement_score": 50,
            "dimension_averages": {
                "action_strength": 60
            }
        },
        {
            "average_achievement_score": 75,
            "dimension_averages": {
                "action_strength": 85
            }
        }
    ]

    result = track_achievement_progress(snapshots)

    assert result["dimension_progress"]["action_strength"] == {
        "initial_score": 60,
        "latest_score": 85,
        "change": 25
    }


def test_requires_two_valid_snapshots():

    snapshots = [
        {
            "average_achievement_score": 70,
            "dimension_averages": {}
        }
    ]

    result = track_achievement_progress(snapshots)

    assert result["progress_status"] == "INSUFFICIENT_DATA"
    assert result["score_progress"] is None


def test_handles_empty_snapshots():

    result = track_achievement_progress([])

    assert result["snapshot_count"] == 0
    assert result["progress_status"] == "INSUFFICIENT_DATA"


def test_ignores_snapshots_without_valid_scores():

    snapshots = [
        {
            "average_achievement_score": None,
            "dimension_averages": {}
        },
        {
            "average_achievement_score": 40,
            "dimension_averages": {}
        },
        {
            "average_achievement_score": 80,
            "dimension_averages": {}
        }
    ]

    result = track_achievement_progress(snapshots)

    assert result["progress_status"] == "IMPROVING"
    assert result["snapshot_count"] == 3
    assert result["score_progress"]["change"] == 40


def test_rejects_invalid_snapshot_list():

    with pytest.raises(ValueError):
        track_achievement_progress("invalid")


def test_rejects_invalid_snapshot():

    with pytest.raises(ValueError):
        track_achievement_progress(["invalid"])


def test_rejects_scores_outside_range():

    snapshots = [
        {
            "average_achievement_score": 120,
            "dimension_averages": {}
        }
    ]

    with pytest.raises(ValueError):
        track_achievement_progress(snapshots)


def test_rejects_invalid_dimension_scores():

    snapshots = [
        {
            "average_achievement_score": 50,
            "dimension_averages": {
                "scope": 150
            }
        }
    ]

    with pytest.raises(ValueError):
        track_achievement_progress(snapshots)


def test_rejects_boolean_scores():

    snapshots = [
        {
            "average_achievement_score": True,
            "dimension_averages": {}
        }
    ]

    with pytest.raises(ValueError):
        track_achievement_progress(snapshots)


def test_marks_human_review_as_required():

    snapshots = [
        {
            "average_achievement_score": 40,
            "dimension_averages": {}
        },
        {
            "average_achievement_score": 80,
            "dimension_averages": {}
        }
    ]

    result = track_achievement_progress(snapshots)

    assert result["human_review_required"] is True
    assert result["independently_verified"] is False