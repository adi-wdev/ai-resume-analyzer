from achievement_fact_validator import validate_achievement_facts


def test_basic_fact_validation():
    result = validate_achievement_facts(
        "Worked on a Java application.",
        {
            "technology": "Java and Spring Boot",
            "impact": "Improved response time by 40%"
        }
    )

    assert result["total_facts_reviewed"] == 2
    assert result["total_review_flags"] > 0
    assert result["validation_status"] == "Review Required"


def test_partial_text_match():
    result = validate_achievement_facts(
        "Worked on a Java application.",
        {"technology": "Java and Spring Boot"}
    )

    assert (
        result["validated_facts"][0]["comparison_status"]
        == "Partially Mentioned in Original Statement"
    )


def test_exact_text_match():
    result = validate_achievement_facts(
        "Developed REST APIs using Java.",
        {"action": "Developed REST APIs using Java."}
    )

    assert (
        result["validated_facts"][0]["comparison_status"]
        == "Mentioned in Original Statement"
    )


def test_metric_detection():
    result = validate_achievement_facts(
        "Improved API performance.",
        {"impact": "Improved response time by 40%"}
    )

    assert result["validated_facts"][0]["contains_metrics"] is True
    assert result["validated_facts"][0]["requires_evidence_review"] is True


def test_no_metrics():
    result = validate_achievement_facts(
        "Developed an application.",
        {"action": "Developed an application"}
    )

    assert result["validated_facts"][0]["contains_metrics"] is False


def test_candidate_claims_not_independently_verified():
    result = validate_achievement_facts(
        "Worked on a Java application.",
        {"technology": "Java"}
    )

    assert result["validated_facts"][0]["independently_verified"] is False


def test_invalid_category():
    try:
        validate_achievement_facts(
            "Worked on an application.",
            {"salary": "10 LPA"}
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_empty_statement():
    try:
        validate_achievement_facts("", {"action": "Developed APIs"})
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_non_string_answer():
    try:
        validate_achievement_facts(
            "Worked on an application.",
            {"action": 123}
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass


if __name__ == "__main__":
    test_basic_fact_validation()
    test_partial_text_match()
    test_exact_text_match()
    test_metric_detection()
    test_no_metrics()
    test_candidate_claims_not_independently_verified()
    test_invalid_category()
    test_empty_statement()
    test_non_string_answer()

    print("\nALL ACHIEVEMENT FACT VALIDATOR TESTS PASSED!")