from achievement_rewriter import rewrite_achievement


def test_complete_achievement_rewriting():
    result = rewrite_achievement({
        "action": "Developed REST APIs",
        "technology": "Java and Spring Boot",
        "problem": "Slow API response times",
        "impact": "Improved response time by 40%",
        "scope": "Used by 1000 users",
        "evidence": "Performance testing"
    })

    assert result["rewrite_status"] == "Draft Generated"
    assert "Developed REST APIs" in result["improved_statement"]
    assert "Java and Spring Boot" in result["improved_statement"]
    assert "40%" in result["improved_statement"]


def test_action_only_rewriting():
    result = rewrite_achievement({
        "action": "Developed REST APIs"
    })

    assert result["rewrite_status"] == "Draft Generated"
    assert result["improved_statement"] is not None


def test_missing_action():
    result = rewrite_achievement({
        "technology": "Java and Spring Boot",
        "impact": "Improved performance by 40%"
    })

    assert result["rewrite_status"] == "Insufficient Information"
    assert result["improved_statement"] is None


def test_empty_facts():
    result = rewrite_achievement({})

    assert result["rewrite_status"] == "Insufficient Information"


def test_independent_verification_notice():
    result = rewrite_achievement({
        "action": "Developed REST APIs",
        "impact": "Improved performance by 40%"
    })

    assert result["independently_verified"] is False


def test_evidence_is_preserved_separately():
    result = rewrite_achievement({
        "action": "Developed REST APIs",
        "evidence": "Performance testing"
    })

    assert result["evidence_context"] == "Performance testing"
    assert "Performance testing" not in result["improved_statement"]


def test_invalid_category():
    try:
        rewrite_achievement({
            "salary": "10 LPA"
        })
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_non_string_answer():
    try:
        rewrite_achievement({
            "action": 123
        })
        assert False, "Expected ValueError"
    except ValueError:
        pass


if __name__ == "__main__":
    test_complete_achievement_rewriting()
    test_action_only_rewriting()
    test_missing_action()
    test_empty_facts()
    test_independent_verification_notice()
    test_evidence_is_preserved_separately()
    test_invalid_category()
    test_non_string_answer()

    print("\nALL ACHIEVEMENT REWRITER TESTS PASSED!")

def test_rewriter_preserves_claim_with_potentially_relevant_evidence():

    from achievement_rewriter import rewrite_achievement

    result = rewrite_achievement(
        {
            "action": "Developed REST APIs using Spring Boot."
        },
        evidence_analysis={
            "claim_assessments": [
                {
                    "claim_category": "action",
                    "support_status": "Potentially Relevant",
                    "relevance_score": 0.8,
                    "matching_terms": ["developed", "apis"],
                    "explanation": "Potentially relevant evidence found."
                }
            ]
        }
    )

    assert result["rewrite_status"] == "Draft Generated"
    assert "Developed REST APIs" in result["improved_statement"]
    assert result["claim_evidence_reviews"][0]["support_status"] == "Potentially Relevant"
    assert result["claim_evidence_reviews"][0]["human_review_required"] is True
    assert result["independently_verified"] is False


def test_rewriter_preserves_claim_with_weak_evidence():

    from achievement_rewriter import rewrite_achievement

    result = rewrite_achievement(
        {
            "action": "Developed REST APIs using Spring Boot."
        },
        evidence_analysis={
            "claim_assessments": [
                {
                    "claim_category": "action",
                    "support_status": "Weak Relevance",
                    "relevance_score": 0.3,
                    "matching_terms": ["developed"],
                    "explanation": "Only weak textual overlap found."
                }
            ]
        }
    )

    review = result["claim_evidence_reviews"][0]

    assert review["support_status"] == "Weak Relevance"
    assert review["human_review_required"] is True
    assert review["independently_verified"] is False
    assert result["independently_verified"] is False


def test_rewriter_marks_claim_unsupported_without_evidence():

    from achievement_rewriter import rewrite_achievement

    result = rewrite_achievement(
        {
            "action": "Developed REST APIs using Spring Boot."
        }
    )

    review = result["claim_evidence_reviews"][0]

    assert review["support_status"] == "Unsupported"
    assert review["relevance_score"] == 0.0
    assert review["human_review_required"] is True
    assert review["independently_verified"] is False
    assert result["independently_verified"] is False
    assert result["improved_statement"] is not None

