import pytest

from achievement_improvement_prioritizer import (
    prioritize_achievement_improvements
)


def test_prioritizes_missing_completeness_information():

    report = {
        "completeness_assessment": {
            "dimensions": {
                "technical_depth": {
                    "status": "MISSING"
                },
                "scope": {
                    "status": "PRESENT"
                }
            }
        }
    }

    result = prioritize_achievement_improvements(report)

    assert result["total_recommendations"] == 1
    assert result["recommendations"][0]["priority"] == "HIGH"
    assert result["recommendations"][0]["category"] == "completeness"


def test_prioritizes_unclear_information():

    report = {
        "completeness_assessment": {
            "dimensions": {
                "technical_depth": {
                    "status": "NEEDS_CLARIFICATION"
                }
            }
        }
    }

    result = prioritize_achievement_improvements(report)

    assert result["total_recommendations"] == 1
    assert result["recommendations"][0]["priority"] == "HIGH"


def test_prioritizes_unsupported_evidence():

    report = {
        "evidence_analysis": {
            "claim_assessments": [
                {
                    "claim_category": "technology",
                    "support_status": "Unsupported"
                }
            ]
        }
    }

    result = prioritize_achievement_improvements(report)

    assert result["total_recommendations"] == 1
    assert result["recommendations"][0]["priority"] == "HIGH"
    assert result["recommendations"][0]["category"] == "evidence"


def test_prioritizes_weakly_relevant_evidence():

    report = {
        "evidence_analysis": {
            "claim_assessments": [
                {
                    "claim_category": "impact",
                    "support_status": "Weak Relevance"
                }
            ]
        }
    }

    result = prioritize_achievement_improvements(report)

    assert result["recommendations"][0]["priority"] == "MEDIUM"


def test_prioritizes_potentially_relevant_evidence():

    report = {
        "evidence_analysis": {
            "claim_assessments": [
                {
                    "claim_category": "scope",
                    "support_status": "Potentially Relevant"
                }
            ]
        }
    }

    result = prioritize_achievement_improvements(report)

    assert result["recommendations"][0]["priority"] == "LOW"


def test_ignores_supported_evidence():

    report = {
        "evidence_analysis": {
            "claim_assessments": [
                {
                    "claim_category": "action",
                    "support_status": "Supported"
                }
            ]
        }
    }

    result = prioritize_achievement_improvements(report)

    assert result["total_recommendations"] == 0


def test_includes_analytics_improvement_areas():

    report = {
        "achievement_analytics": {
            "improvement_areas": [
                "scope",
                "business_impact"
            ]
        }
    }

    result = prioritize_achievement_improvements(report)

    assert result["total_recommendations"] == 2
    assert all(
        item["category"] == "quality"
        for item in result["recommendations"]
    )


def test_high_priority_recommendations_come_first():

    report = {
        "completeness_assessment": {
            "dimensions": {
                "technical_depth": {
                    "status": "MISSING"
                }
            }
        },
        "evidence_analysis": {
            "claim_assessments": [
                {
                    "claim_category": "impact",
                    "support_status": "Potentially Relevant"
                }
            ]
        }
    }

    result = prioritize_achievement_improvements(report)

    priorities = [
        item["priority"]
        for item in result["recommendations"]
    ]

    assert priorities == ["HIGH", "LOW"]


def test_generates_correct_priority_summary():

    report = {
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

    result = prioritize_achievement_improvements(report)

    assert result["priority_summary"] == {
        "HIGH": 1,
        "MEDIUM": 1,
        "LOW": 0
    }


def test_handles_empty_report():

    result = prioritize_achievement_improvements({})

    assert result["total_recommendations"] == 0
    assert result["overall_status"] == "NO_IMPROVEMENTS_IDENTIFIED"


def test_rejects_invalid_report():

    with pytest.raises(ValueError):
        prioritize_achievement_improvements("invalid report")


def test_marks_human_review_as_required():

    result = prioritize_achievement_improvements({})

    assert result["human_review_required"] is True
    assert result["independently_verified"] is False


def test_evidence_recommendation_includes_claim_and_supplied_evidence():
    report = {
        "evidence_analysis": {
            "claim_assessments": [{
                "claim_category": "impact",
                "claim": "Reduced API latency by 35%",
                "evidence": "Benchmark report from the project",
                "support_status": "Unsupported"
            }]
        }
    }

    result = prioritize_achievement_improvements(report)
    recommendation = result["recommendations"][0]

    assert recommendation["claim"] == "Reduced API latency by 35%"
    assert recommendation["evidence"] == "Benchmark report from the project"
    assert recommendation["priority"] == "HIGH"
    assert recommendation["priority_score"] == 90
    assert recommendation["priority_reason"]
    assert result["independently_verified"] is False
    assert result["human_review_required"] is True


def test_recommendations_are_sorted_by_heuristic_score():
    report = {
        "completeness_assessment": {
            "dimensions": {
                "problem_clarity": {"status": "MISSING"},
                "impact": {"status": "NEEDS_CLARIFICATION"}
            }
        },
        "evidence_analysis": {
            "claim_assessments": [{
                "claim_category": "impact",
                "claim": "Improved performance",
                "evidence": "General project notes",
                "support_status": "Unsupported"
            }]
        }
    }

    recommendations = prioritize_achievement_improvements(
        report
    )["recommendations"]

    scores = [item["priority_score"] for item in recommendations]
    assert scores == sorted(scores, reverse=True)


def test_quality_recommendation_has_transparent_reason_and_score():
    result = prioritize_achievement_improvements({
        "achievement_analytics": {
            "improvement_areas": ["specificity"]
        }
    })

    recommendation = result["recommendations"][0]
    assert recommendation["category"] == "quality"
    assert 0 <= recommendation["priority_score"] <= 100
    assert recommendation["priority_reason"]
