import pytest

from achievement_evidence_analyzer import (
    extract_achievement_claims,
    normalize_evidence_text,
    calculate_textual_relevance,
    assess_claim_evidence,
    analyze_achievement_evidence
)


def test_claim_extraction():
    result = extract_achievement_claims({
        "action": "Developed REST APIs",
        "technology": "Java and Spring Boot",
        "evidence": "Performance testing"
    })

    assert result["total_claims"] == 2
    assert len(result["claims"]) == 2
    assert all(
        claim["claim_category"] != "evidence"
        for claim in result["claims"]
    )


def test_evidence_is_not_treated_as_claim():
    result = extract_achievement_claims({
        "action": "Developed APIs",
        "evidence": "Performance testing"
    })

    assert result["total_claims"] == 1


def test_textual_relevance():
    result = calculate_textual_relevance(
        "Improved API response time",
        "Measured API response times before and after optimization"
    )

    assert result["relevance_score"] > 0
    assert "api" in result["matching_terms"]


def test_impact_evidence_relevance():
    claim = {
        "claim_category": "impact",
        "claim": "Improved response time by 40%"
    }

    result = assess_claim_evidence(
        claim,
        "Measured API response times before and after optimization"
    )

    assert result["support_status"] == "Potentially Relevant"


def test_scope_claim_not_supported_by_performance_evidence():
    claim = {
        "claim_category": "scope",
        "claim": "Used by 1000 users"
    }

    result = assess_claim_evidence(
        claim,
        "Measured API response times before and after optimization"
    )

    assert result["support_status"] == "Unsupported"


def test_missing_evidence():
    claim = {
        "claim_category": "impact",
        "claim": "Improved performance by 40%"
    }

    result = assess_claim_evidence(claim, "")

    assert result["support_status"] == "Unsupported"
    assert result["human_review_required"] is True


def test_weak_relevance():
    claim = {
        "claim_category": "action",
        "claim": "Developed REST APIs"
    }

    result = assess_claim_evidence(
        claim,
        "REST APIs"
    )

    assert result["support_status"] == "Weak Relevance"


def test_complete_analysis():
    result = analyze_achievement_evidence({
        "action": "Developed REST APIs",
        "impact": "Improved response time by 40%",
        "scope": "Used by 1000 users",
        "evidence": (
            "Measured API response times before and after optimization"
        )
    })

    assert result["analysis_status"] == "Completed"
    assert result["total_claims_analyzed"] == 3
    assert len(result["claim_assessments"]) == 3


def test_independent_verification_is_false():
    result = analyze_achievement_evidence({
        "action": "Developed REST APIs",
        "evidence": "Code implementation records"
    })

    assert result["independently_verified"] is False

    for assessment in result["claim_assessments"]:
        assert assessment["independently_verified"] is False
        assert assessment["human_review_required"] is True


def test_invalid_category():
    with pytest.raises(ValueError):
        analyze_achievement_evidence({
            "salary": "10 LPA"
        })


def test_non_string_answer():
    with pytest.raises(ValueError):
        analyze_achievement_evidence({
            "action": 123
        })


def test_empty_candidate_facts():
    result = analyze_achievement_evidence({})

    assert result["analysis_status"] == "Completed"
    assert result["total_claims_analyzed"] == 0


def test_non_string_evidence():
    with pytest.raises(ValueError):
        analyze_achievement_evidence({
            "action": "Developed APIs",
            "evidence": 123
        })

def test_business_word_is_preserved():

    result = normalize_evidence_text("business")

    assert "business" in result
    assert "busines" not in result


def test_analysis_word_is_preserved():

    result = normalize_evidence_text("analysis")

    assert "analysis" in result
    assert "analysi" not in result


def test_status_word_is_preserved():

    result = normalize_evidence_text("status")

    assert "status" in result
    assert "statu" not in result


def test_process_word_is_preserved():

    result = normalize_evidence_text("process")

    assert "process" in result
    assert "proces" not in result


def test_missing_evidence_has_consistent_response_structure():

    claim = {
        "claim_category": "impact",
        "claim": "Improved performance by 40%"
    }

    result = assess_claim_evidence(claim, "")

    assert "matching_category_indicators" in result
    assert result["matching_category_indicators"] == []
    assert "matching_terms" in result
    assert "relevance_score" in result
    assert "explanation" in result