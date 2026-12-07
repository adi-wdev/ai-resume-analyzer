import pytest
import achievement_intelligence_engine as engine


@pytest.fixture
def mock_engine_dependencies(monkeypatch):

    monkeypatch.setattr(
        engine,
        "score_achievement",
        lambda statement: {
            "score": 80,
            "rating": "Strong"
        }
    )

    monkeypatch.setattr(
        engine,
        "analyze_achievement_scores",
        lambda scores: {
            "total_achievements": len(scores),
            "average_score": 80
        }
    )

    monkeypatch.setattr(
        engine,
        "analyze_achievement_quality",
        lambda text: {
            "analyzed": True,
            "text": text
        }
    )

    monkeypatch.setattr(
        engine,
        "assess_achievement_completeness",
        lambda facts: {
            "overall_status": "NEEDS_REVIEW"
        }
    )

    monkeypatch.setattr(
        engine,
        "analyze_achievement_evidence",
        lambda facts: {
            "evidence_available": True
        }
    )

    monkeypatch.setattr(
        engine,
        "rewrite_achievement",
        lambda facts, evidence_analysis=None: {
            "rewritten": True,
            "evidence_analysis": evidence_analysis
        }
    )


def test_engine_returns_consistent_report(mock_engine_dependencies):

    result = engine.run_achievement_intelligence(
        achievements=[
            "Developed REST APIs using Spring Boot."
        ]
    )

    assert result["engine"] == "Achievement Intelligence Engine"
    assert result["engine_version"] == "1.4"
    assert result["achievement_count"] == 1
    assert len(result["scored_achievements"]) == 1
    assert result["achievement_analytics"]["average_score"] == 80


def test_engine_handles_empty_input(mock_engine_dependencies):

    result = engine.run_achievement_intelligence()

    assert result["achievement_count"] == 0
    assert result["scored_achievements"] == []
    assert result["resume_analysis"] is None
    assert result["completeness_assessment"] is None
    assert result["evidence_analysis"] is None
    assert result["achievement_rewriting"] is None


def test_engine_scores_multiple_achievements(mock_engine_dependencies):

    achievements = [
        "Developed REST APIs using Spring Boot.",
        "Improved API response time by 40%.",
        "Automated database backup operations."
    ]

    result = engine.run_achievement_intelligence(
        achievements=achievements
    )

    assert result["achievement_count"] == 3
    assert len(result["scored_achievements"]) == 3

    for item in result["scored_achievements"]:
        assert item["score"] == 80
        assert item["rating"] == "Strong"


def test_engine_runs_resume_analysis_when_text_provided(
    mock_engine_dependencies
):

    result = engine.run_achievement_intelligence(
        resume_text="Developed REST APIs using Spring Boot."
    )

    assert result["resume_analysis"]["analyzed"] is True


def test_engine_skips_resume_analysis_for_empty_text(
    mock_engine_dependencies
):

    result = engine.run_achievement_intelligence(
        resume_text="   "
    )

    assert result["resume_analysis"] is None


def test_engine_runs_candidate_intelligence_pipeline(
    mock_engine_dependencies
):

    facts = {
        "action": "Developed REST APIs.",
        "technology": "Java and Spring Boot.",
        "impact": "Reduced response time by 30%."
    }

    result = engine.run_achievement_intelligence(
        candidate_facts=facts
    )

    assert result["completeness_assessment"]["overall_status"] == (
        "NEEDS_REVIEW"
    )

    assert result["evidence_analysis"]["evidence_available"] is True

    assert result["achievement_rewriting"]["rewritten"] is True


def test_evidence_analysis_is_passed_to_rewriter(
    mock_engine_dependencies,
    monkeypatch
):

    captured = {}

    def mock_rewriter(facts, evidence_analysis=None):

        captured["facts"] = facts
        captured["evidence_analysis"] = evidence_analysis

        return {"rewritten": True}

    monkeypatch.setattr(
        engine,
        "rewrite_achievement",
        mock_rewriter
    )

    facts = {"action": "Developed an application."}

    engine.run_achievement_intelligence(
        candidate_facts=facts
    )

    assert captured["facts"] == facts
    assert captured["evidence_analysis"] == {
        "evidence_available": True
    }


def test_engine_rejects_non_list_achievements():

    with pytest.raises(ValueError, match="achievements must be a list"):

        engine.run_achievement_intelligence(
            achievements="Developed REST APIs."
        )


@pytest.mark.parametrize(
    "achievements",
    [
        ["", "Developed APIs."],
        ["   "],
        [None],
        [123]
    ]
)
def test_engine_rejects_invalid_achievement_statements(
    achievements
):

    with pytest.raises(ValueError):

        engine.run_achievement_intelligence(
            achievements=achievements
        )


def test_engine_rejects_invalid_resume_text():

    with pytest.raises(ValueError, match="resume_text must be a string"):

        engine.run_achievement_intelligence(
            resume_text=123
        )


def test_engine_rejects_invalid_candidate_facts():

    with pytest.raises(
        ValueError,
        match="candidate_facts must be a dictionary"
    ):

        engine.run_achievement_intelligence(
            candidate_facts="invalid"
        )


def test_engine_preserves_trust_and_reliability_disclosures(
    mock_engine_dependencies
):

    result = engine.run_achievement_intelligence(
        achievements=["Developed REST APIs."]
    )

    trust = result["trust_and_reliability"]

    assert trust["independently_verified"] is False
    assert trust["human_review_required"] is True
    assert trust["accuracy_notice"]

# --------------------------------------------------
# Achievement Progress Tracker Integration Tests
# --------------------------------------------------


def test_engine_integrates_historical_progress_tracking(
    mock_engine_dependencies
):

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

    result = engine.run_achievement_intelligence(
        achievements=["Developed REST APIs."],
        progress_snapshots=snapshots
    )

    progress = result["achievement_progress"]

    assert progress is not None
    assert progress["progress_status"] == "IMPROVING"
    assert progress["score_progress"]["change"] == 30


def test_engine_returns_none_when_progress_snapshots_are_missing(
    mock_engine_dependencies
):

    result = engine.run_achievement_intelligence(
        achievements=["Developed REST APIs."]
    )

    assert result["achievement_progress"] is None


def test_engine_handles_insufficient_progress_snapshots(
    mock_engine_dependencies
):

    snapshots = [
        {
            "average_achievement_score": 70,
            "dimension_averages": {
                "specificity": 60,
                "scope": 50
            }
        }
    ]

    result = engine.run_achievement_intelligence(
        progress_snapshots=snapshots
    )

    assert result["achievement_progress"]["progress_status"] == (
        "INSUFFICIENT_DATA"
    )


def test_engine_rejects_invalid_progress_snapshots(
    mock_engine_dependencies
):

    with pytest.raises(ValueError):

        engine.run_achievement_intelligence(
            progress_snapshots="invalid"
        )
