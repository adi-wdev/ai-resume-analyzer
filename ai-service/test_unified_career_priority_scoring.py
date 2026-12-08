import unified_career_intelligence_engine as engine


def test_critical_recommendation_scores_higher_than_low():

    critical = {
        "priority": "critical",
        "sources": ["career_readiness"],
        "original_details": []
    }

    low = {
        "priority": "low",
        "sources": ["career_readiness"],
        "original_details": []
    }

    critical_result = (
        engine.calculate_recommendation_priority(critical)
    )

    low_result = (
        engine.calculate_recommendation_priority(low)
    )

    assert critical_result["score"] > low_result["score"]


def test_higher_skill_importance_increases_score():

    low_importance = {
        "priority": "high",
        "sources": ["skill_gap_analysis"],
        "original_details": [
            {"priority": 3}
        ]
    }

    high_importance = {
        "priority": "high",
        "sources": ["skill_gap_analysis"],
        "original_details": [
            {"priority": 10}
        ]
    }

    low_result = (
        engine.calculate_recommendation_priority(low_importance)
    )

    high_result = (
        engine.calculate_recommendation_priority(high_importance)
    )

    assert high_result["score"] > low_result["score"]


def test_multiple_sources_increase_support_score():

    single_source = {
        "priority": "high",
        "sources": ["career_readiness"],
        "original_details": []
    }

    multiple_sources = {
        "priority": "high",
        "sources": [
            "career_readiness",
            "skill_gap_analysis",
            "achievement_intelligence"
        ],
        "original_details": []
    }

    single_result = (
        engine.calculate_recommendation_priority(single_source)
    )

    multiple_result = (
        engine.calculate_recommendation_priority(
            multiple_sources
        )
    )

    assert multiple_result["score"] > single_result["score"]


def test_priority_score_stays_within_valid_range():

    recommendation = {
        "priority": "critical",
        "sources": [
            "career_readiness",
            "skill_gap_analysis",
            "achievement_intelligence"
        ],
        "original_details": [
            {"priority": 10}
        ]
    }

    result = engine.calculate_recommendation_priority(
        recommendation
    )

    assert 0 <= result["score"] <= 100


def test_priority_score_contains_component_breakdown():

    recommendation = {
        "priority": "high",
        "sources": ["career_readiness"],
        "original_details": [
            {"priority": 8}
        ]
    }

    result = engine.calculate_recommendation_priority(
        recommendation
    )

    components = result["components"]

    assert components["existing_priority"]["score"] == 80

    assert components["skill_importance"]["score"] == 80

    assert components["multi_engine_support"]["score"] == 40

    assert components["existing_priority"]["weight"] == 0.50

    assert components["skill_importance"]["weight"] == 0.30

    assert components["multi_engine_support"]["weight"] == 0.20


def test_missing_skill_priority_uses_neutral_default():

    recommendation = {
        "priority": "medium",
        "sources": ["career_readiness"],
        "original_details": []
    }

    result = engine.calculate_recommendation_priority(
        recommendation
    )

    assert (
        result["components"]["skill_importance"]["score"]
        == 50
    )


def test_invalid_numeric_skill_priority_is_bounded():

    recommendation = {
        "priority": "high",
        "sources": ["skill_gap_analysis"],
        "original_details": [
            {"priority": 100}
        ]
    }

    result = engine.calculate_recommendation_priority(
        recommendation
    )

    assert (
        result["components"]["skill_importance"]["score"]
        == 100
    )


def test_duplicate_sources_do_not_inflate_support():

    recommendation = {
        "priority": "high",
        "sources": [
            "career_readiness",
            "career_readiness",
            "career_readiness"
        ],
        "original_details": []
    }

    result = engine.calculate_recommendation_priority(
        recommendation
    )

    assert result["source_count"] == 1

    assert (
        result["components"]["multi_engine_support"]["score"]
        == 40
    )


def test_deduplicated_recommendations_receive_scores():

    recommendations = [
        {
            "source": "career_readiness",
            "priority": "high",
            "action": "Develop Docker",
            "skills": ["Docker"],
            "original_details": {}
        },
        {
            "source": "skill_gap_analysis",
            "priority": "high",
            "action": "Develop Docker for the target role.",
            "skills": ["Docker"],
            "original_details": {"priority": 9}
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert len(result) == 1

    assert "priority_score" in result[0]

    assert "priority_scoring" in result[0]

    assert result[0]["priority_score"] > 0

    assert result[0]["priority_scoring"]["source_count"] == 2


def test_score_formula_is_exposed():

    recommendation = {
        "priority": "medium",
        "sources": ["career_readiness"],
        "original_details": []
    }

    result = engine.calculate_recommendation_priority(
        recommendation
    )

    assert "formula" in result

    assert "interpretation" in result