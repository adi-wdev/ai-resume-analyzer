from types import SimpleNamespace

from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


# --------------------------------------------------
# Existing Manual Achievement Progress Tests
# --------------------------------------------------


def test_api_returns_historical_achievement_progress():

    snapshots = [
        {
            "average_achievement_score": 50,
            "dimension_averages": {
                "specificity": 40,
                "scope": 50
            }
        },
        {
            "average_achievement_score": 80,
            "dimension_averages": {
                "specificity": 75,
                "scope": 60
            }
        }
    ]

    response = client.post(
        "/achievement-intelligence",
        json={
            "achievements": ["Developed REST APIs."],
            "progress_snapshots": snapshots
        }
    )

    assert response.status_code == 200

    result = response.json()["result"]
    progress = result["achievement_progress"]

    assert progress is not None
    assert progress["progress_status"] == "IMPROVING"
    assert progress["score_progress"]["change"] == 30


def test_api_returns_none_when_snapshots_are_missing():

    response = client.post(
        "/achievement-intelligence",
        json={
            "achievements": ["Developed REST APIs."]
        }
    )

    assert response.status_code == 200

    result = response.json()["result"]

    assert result["achievement_progress"] is None


def test_api_handles_insufficient_historical_data():

    response = client.post(
        "/achievement-intelligence",
        json={
            "progress_snapshots": [
                {
                    "average_achievement_score": 70,
                    "dimension_averages": {
                        "specificity": 60,
                        "scope": 50
                    }
                }
            ]
        }
    )

    assert response.status_code == 200

    progress = response.json()["result"]["achievement_progress"]

    assert progress["progress_status"] == "INSUFFICIENT_DATA"


def test_api_rejects_invalid_progress_snapshots():

    response = client.post(
        "/achievement-intelligence",
        json={
            "progress_snapshots": [
                {
                    "average_achievement_score": 150,
                    "dimension_averages": {
                        "specificity": 60
                    }
                }
            ]
        }
    )

    assert response.status_code == 400


# --------------------------------------------------
# Automatic Database-Backed Progress Tests
# --------------------------------------------------


def mock_engine_result(average_score=75):

    return {
        "engine": "Achievement Intelligence Engine",
        "engine_version": "1.3",
        "achievement_count": 1,
        "achievement_analytics": {
            "total_achievements": 1,
            "average_score": average_score,
            "dimension_analysis": {
                "specificity": {
                    "average_score": 80,
                    "weight": 20
                },
                "scope": {
                    "average_score": 60,
                    "weight": 15
                }
            }
        },
        "achievement_progress": None
    }


def test_automatic_tracking_creates_snapshot(monkeypatch):

    saved_snapshots = []

    historical_snapshots = [
        SimpleNamespace(
            average_achievement_score=75,
            dimension_averages={
                "specificity": 80,
                "scope": 60
            }
        )
    ]

    def mock_create_snapshot(**kwargs):
        saved_snapshots.append(kwargs)

    monkeypatch.setattr(
        main,
        "run_achievement_intelligence",
        lambda **kwargs: mock_engine_result(75)
    )

    monkeypatch.setattr(
        main,
        "create_progress_snapshot",
        mock_create_snapshot
    )

    monkeypatch.setattr(
        main,
        "get_candidate_progress_snapshots",
        lambda candidate_id: historical_snapshots
    )

    response = client.post(
        "/achievement-intelligence",
        json={
            "candidate_id": 1,
            "achievements": ["Improved API response time by 40%"]
        }
    )

    assert response.status_code == 200

    assert len(saved_snapshots) == 1

    assert saved_snapshots[0]["candidate_id"] == 1
    assert saved_snapshots[0]["average_achievement_score"] == 75
    assert saved_snapshots[0]["achievement_count"] == 1

    progress = response.json()["result"]["achievement_progress"]

    assert progress["snapshot_count"] == 1
    assert progress["progress_status"] == "INSUFFICIENT_DATA"


def test_automatic_tracking_calculates_historical_progress(monkeypatch):

    historical_snapshots = [
        SimpleNamespace(
            average_achievement_score=60,
            dimension_averages={
                "specificity": 50,
                "scope": 40
            }
        ),
        SimpleNamespace(
            average_achievement_score=80,
            dimension_averages={
                "specificity": 75,
                "scope": 60
            }
        )
    ]

    monkeypatch.setattr(
        main,
        "run_achievement_intelligence",
        lambda **kwargs: mock_engine_result(80)
    )

    monkeypatch.setattr(
        main,
        "create_progress_snapshot",
        lambda **kwargs: None
    )

    monkeypatch.setattr(
        main,
        "get_candidate_progress_snapshots",
        lambda candidate_id: historical_snapshots
    )

    response = client.post(
        "/achievement-intelligence",
        json={
            "candidate_id": 1,
            "achievements": ["Improved API response time by 40%"]
        }
    )

    assert response.status_code == 200

    progress = response.json()["result"]["achievement_progress"]

    assert progress["snapshot_count"] == 2
    assert progress["progress_status"] == "IMPROVING"
    assert progress["score_progress"]["change"] == 20


def test_automatic_tracking_handles_invalid_candidate(monkeypatch):

    monkeypatch.setattr(
        main,
        "run_achievement_intelligence",
        lambda **kwargs: mock_engine_result(75)
    )

    def mock_create_snapshot(**kwargs):
        raise ValueError("Candidate not found with ID: 999")

    monkeypatch.setattr(
        main,
        "create_progress_snapshot",
        mock_create_snapshot
    )

    response = client.post(
        "/achievement-intelligence",
        json={
            "candidate_id": 999,
            "achievements": ["Improved API response time by 40%"]
        }
    )

    assert response.status_code == 400

    assert "Candidate not found" in response.json()["detail"]


def test_automatic_tracking_skips_snapshot_without_valid_score(monkeypatch):

    monkeypatch.setattr(
        main,
        "run_achievement_intelligence",
        lambda **kwargs: mock_engine_result(None)
    )

    def unexpected_snapshot_creation(**kwargs):
        raise AssertionError("Snapshot should not be created")

    monkeypatch.setattr(
        main,
        "create_progress_snapshot",
        unexpected_snapshot_creation
    )

    monkeypatch.setattr(
        main,
        "get_candidate_progress_snapshots",
        lambda candidate_id: []
    )

    response = client.post(
        "/achievement-intelligence",
        json={
            "candidate_id": 1,
            "achievements": []
        }
    )

    assert response.status_code == 200

    result = response.json()["result"]

    assert result["achievement_progress"] is None


def test_api_rejects_non_positive_candidate_id():

    response = client.post(
        "/achievement-intelligence",
        json={
            "candidate_id": 0,
            "achievements": ["Developed REST APIs."]
        }
    )

    assert response.status_code == 422