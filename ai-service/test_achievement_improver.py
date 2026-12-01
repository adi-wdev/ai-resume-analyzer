from achievement_improver import analyze_achievement_for_improvement


def test_basic_achievement_improvement():

    result = analyze_achievement_for_improvement(
        "Developed REST APIs using Java."
    )

    assert result["original_statement"] == (
        "Developed REST APIs using Java."
    )

    assert 0 <= result["current_score"] <= 100

    assert isinstance(result["strengths"], list)

    assert isinstance(result["improvement_details"], list)

    assert result["total_improvement_areas"] > 0

    assert result["rewrite_status"] == "Not Generated"

    print("Basic achievement improvement test passed!")


def test_missing_metrics_detection():

    result = analyze_achievement_for_improvement(
        "Developed REST APIs using Java."
    )

    weak_dimensions = [
        item["dimension"]
        for item in result["improvement_details"]
    ]

    assert "measurable_impact" in weak_dimensions

    assert "scope" in weak_dimensions

    print("Missing metrics detection passed!")


def test_targeted_questions():

    result = analyze_achievement_for_improvement(
        "Developed REST APIs using Java."
    )

    for item in result["improvement_details"]:

        assert item["question"]

        assert item["guidance"]

    print("Targeted questions test passed!")


def test_empty_statement():

    try:
        analyze_achievement_for_improvement("")

        assert False, "Expected ValueError."

    except ValueError as error:

        assert str(error) == (
            "Achievement statement cannot be empty."
        )

    print("Empty statement validation passed!")


if __name__ == "__main__":

    test_basic_achievement_improvement()
    test_missing_metrics_detection()
    test_targeted_questions()
    test_empty_statement()

    print("\nALL ACHIEVEMENT IMPROVER TESTS PASSED!")