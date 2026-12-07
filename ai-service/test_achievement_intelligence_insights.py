import pytest

from achievement_intelligence_insights import (
    generate_achievement_intelligence_insights
)


def test_generates_insights_for_strong_achievements():

    report = {
        "scored_achievements": [
            {
                "score": 85,
                "dimensions": {
                    "action_strength": 90,
                    "measurable_impact": 80,
                    "specificity": 85
                }
            }
        ]
    }

    result = generate_achievement_intelligence_insights(report)

    assert result["average_achievement_score"] == 85
    assert result["total_insights"] > 0
    assert any(
        insight["category"] == "overall_quality"
        for insight in result["insights"]
    )


def test_identifies_low_overall_quality():

    report = {
        "scored_achievements": [
            {
                "score": 25,
                "dimensions": {}
            }
        ]
    }

    result = generate_achievement_intelligence_insights(report)

    assert any(
        insight["title"] == "Achievement quality needs improvement"
        for insight in result["insights"]
    )


def test_identifies_recurring_strengths():

    report = {
        "scored_achievements": [
            {
                "score": 80,
                "dimensions": {
                    "action_strength": 90
                }
            },
            {
                "score": 85,
                "dimensions": {
                    "action_strength": 80
                }
            }
        ]
    }

    result = generate_achievement_intelligence_insights(report)

    assert any(
        insight["category"] == "recurring_strength"
        for insight in result["insights"]
    )


def test_identifies_recurring_weaknesses():

    report = {
        "scored_achievements": [
            {
                "score": 30,
                "dimensions": {
                    "scope": 20
                }
            },
            {
                "score": 35,
                "dimensions": {
                    "scope": 30
                }
            }
        ]
    }

    result = generate_achievement_intelligence_insights(report)

    assert any(
        insight["category"] == "recurring_weakness"
        for insight in result["insights"]
    )


def test_identifies_missing_measurable_impact():

    report = {
        "scored_achievements": [
            {
                "score": 40,
                "dimensions": {
                    "measurable_impact": 0
                }
            }
        ]
    }

    result = generate_achievement_intelligence_insights(report)

    assert any(
        insight["category"] == "measurable_impact"
        for insight in result["insights"]
    )


def test_identifies_incomplete_information():

    report = {
        "scored_achievements": [],
        "completeness_assessment": {
            "dimensions": {
                "technical_depth": {
                    "status": "MISSING"
                },
                "scope": {
                    "status": "NEEDS_CLARIFICATION"
                }
            }
        }
    }

    result = generate_achievement_intelligence_insights(report)

    categories = [
        insight["category"]
        for insight in result["insights"]
    ]

    assert "completeness" in categories


def test_identifies_unsupported_evidence():

    report = {
        "scored_achievements": [],
        "evidence_analysis": {
            "claim_assessments": [
                {
                    "claim_category": "technology",
                    "support_status": "Unsupported"
                }
            ]
        }
    }

    result = generate_achievement_intelligence_insights(report)

    assert any(
        insight["category"] == "evidence"
        for insight in result["insights"]
    )


def test_identifies_weak_evidence_relevance():

    report = {
        "scored_achievements": [],
        "evidence_analysis": {
            "claim_assessments": [
                {
                    "claim_category": "impact",
                    "support_status": "Weak Relevance"
                }
            ]
        }
    }

    result = generate_achievement_intelligence_insights(report)

    assert any(
        insight["type"] == "improvement_pattern"
        and insight["category"] == "evidence"
        for insight in result["insights"]
    )


def test_handles_empty_report():

    result = generate_achievement_intelligence_insights({})

    assert result["achievement_count"] == 0
    assert result["average_achievement_score"] is None
    assert result["total_insights"] == 0


def test_calculates_dimension_averages():

    report = {
        "scored_achievements": [
            {
                "score": 70,
                "dimensions": {
                    "action_strength": 80
                }
            },
            {
                "score": 90,
                "dimensions": {
                    "action_strength": 100
                }
            }
        ]
    }

    result = generate_achievement_intelligence_insights(report)

    assert result["dimension_averages"]["action_strength"] == 90


def test_generates_correct_insight_counts():

    report = {
        "scored_achievements": [
            {
                "score": 20,
                "dimensions": {
                    "scope": 10
                }
            }
        ]
    }

    result = generate_achievement_intelligence_insights(report)

    assert result["insight_counts"]["weaknesses"] >= 1


def test_rejects_invalid_report():

    with pytest.raises(ValueError):
        generate_achievement_intelligence_insights("invalid")


def test_rejects_invalid_scored_achievements():

    report = {
        "scored_achievements": "invalid"
    }

    with pytest.raises(ValueError):
        generate_achievement_intelligence_insights(report)


def test_marks_human_review_as_required():

    result = generate_achievement_intelligence_insights({})

    assert result["human_review_required"] is True
    assert result["independently_verified"] is False


def test_insights_include_actionable_recommended_actions():
    result = generate_achievement_intelligence_insights({
        "scored_achievements": [{
            "score": 30,
            "dimensions": {"measurable_impact": 0}
        }],
        "evidence_analysis": {
            "claim_assessments": [{
                "support_status": "Unsupported"
            }]
        }
    })

    assert result["insights"]
    assert all(
        isinstance(item.get("recommended_action"), str)
        and item["recommended_action"]
        for item in result["insights"]
    )
    assert result["independently_verified"] is False
    assert result["human_review_required"] is True
