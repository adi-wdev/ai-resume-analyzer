from achievement_scorer import score_achievement
from achievement_analytics import analyze_achievement_scores


def test_basic_achievement_analytics():

    statements = [
        "Developed a REST API using Java and Spring Boot.",
        "Improved API response time by 40%.",
        "Reduced operational costs by ₹5 lakh.",
        "Built a platform serving 10000 users."
    ]

    scored = [
        {
            "statement": statement,
            **score_achievement(statement)
        }
        for statement in statements
    ]

    result = analyze_achievement_scores(scored)

    assert result["total_achievements"] == 4

    assert result["average_score"] is not None

    assert 0 <= result["average_score"] <= 100

    assert isinstance(result["dimension_analysis"], dict)

    assert isinstance(result["strongest_dimensions"], list)

    assert isinstance(result["improvement_areas"], list)

    assert isinstance(result["recommendations"], list)

    assert isinstance(result["rating_distribution"], dict)

    assert result["overall_insight"]

    print("Basic achievement analytics passed!")


def test_dimension_analysis():

    statement = "Improved API response time by 40%."

    scored = [{
        "statement": statement,
        **score_achievement(statement)
    }]

    result = analyze_achievement_scores(scored)

    assert "action_strength" in result["dimension_analysis"]

    assert (
        result["dimension_analysis"]["action_strength"]["average_score"]
        == 100
    )

    assert (
        result["dimension_analysis"]["measurable_impact"]["average_score"]
        == 100
    )

    print("Dimension analysis passed!")


def test_empty_achievement_analytics():

    result = analyze_achievement_scores([])

    assert result["total_achievements"] == 0

    assert result["average_score"] is None

    assert result["dimension_analysis"] == {}

    assert result["recommendations"] == []

    assert result["overall_insight"]

    print("Empty achievement analytics passed!")


def test_rating_distribution():

    statements = [
        "Developed a REST API using Java and Spring Boot.",
        "Improved API response time by 40%.",
        "Reduced operational costs by ₹5 lakh."
    ]

    scored = [
        {
            "statement": statement,
            **score_achievement(statement)
        }
        for statement in statements
    ]

    result = analyze_achievement_scores(scored)

    assert sum(
        result["rating_distribution"].values()
    ) == 3

    print("Rating distribution passed!")


if __name__ == "__main__":

    test_basic_achievement_analytics()

    test_dimension_analysis()

    test_empty_achievement_analytics()

    test_rating_distribution()

    print("\nALL ACHIEVEMENT ANALYTICS TESTS PASSED!")