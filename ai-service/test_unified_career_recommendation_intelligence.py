import unified_career_intelligence_engine as engine


def test_priority_normalization():

    assert engine.normalize_priority("HIGH") == "high"
    assert engine.normalize_priority("Medium") == "medium"
    assert engine.normalize_priority("low") == "low"
    assert engine.normalize_priority("unknown") == "medium"
    assert engine.normalize_priority(None) == "medium"


def test_skill_normalization():

    result = engine.normalize_skill_list([
        "Java",
        "Python",
        "Java",
        " java ",
        "",
        None
    ])

    assert result == ["Java", "Python"]


def test_action_normalization():

    result = engine.normalize_action_text(
        "  Develop   Practical   Docker Experience  "
    )

    assert result == "develop practical docker experience"


def test_skill_recommendations_are_merged():

    recommendations = [
        {
            "source": "career_readiness",
            "priority": "medium",
            "action": "Develop Docker",
            "skills": ["Docker"],
            "original_details": {}
        },
        {
            "source": "skill_gap_analysis",
            "priority": "high",
            "action": "Develop Docker for the target role.",
            "skills": ["Docker"],
            "original_details": {}
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert len(result) == 1

    assert result[0]["priority"] == "high"

    assert result[0]["skills"] == ["Docker"]

    assert set(result[0]["sources"]) == {
        "career_readiness",
        "skill_gap_analysis"
    }

    assert result[0]["merged_recommendation_count"] == 2

    assert result[0]["deduplication_applied"] is True


def test_different_skills_are_not_merged():

    recommendations = [
        {
            "source": "skill_gap_analysis",
            "priority": "high",
            "action": "Develop Docker",
            "skills": ["Docker"],
            "original_details": {}
        },
        {
            "source": "skill_gap_analysis",
            "priority": "medium",
            "action": "Develop Python",
            "skills": ["Python"],
            "original_details": {}
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert len(result) == 2


def test_identical_actions_without_skills_are_merged():

    recommendations = [
        {
            "source": "career_readiness",
            "priority": "medium",
            "action": "Improve project documentation",
            "skills": [],
            "original_details": {}
        },
        {
            "source": "achievement_intelligence",
            "priority": "high",
            "action": "  Improve   project documentation ",
            "skills": [],
            "original_details": {}
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert len(result) == 1

    assert result[0]["priority"] == "high"

    assert result[0]["merged_recommendation_count"] == 2


def test_priority_sorting():

    recommendations = [
        {
            "source": "test",
            "priority": "low",
            "action": "Low priority action",
            "skills": [],
            "original_details": {}
        },
        {
            "source": "test",
            "priority": "critical",
            "action": "Critical priority action",
            "skills": [],
            "original_details": {}
        },
        {
            "source": "test",
            "priority": "medium",
            "action": "Medium priority action",
            "skills": [],
            "original_details": {}
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert [
        item["priority"] for item in result
    ] == [
        "critical",
        "medium",
        "low"
    ]


def test_recommendation_intelligence_collects_all_sources():

    readiness = {
        "next_actions": [
            {
                "priority": "HIGH",
                "action": "Improve practical experience",
                "skills": ["Java"]
            }
        ]
    }

    skill_gaps = {
        "skill_gaps": [
            {
                "skill": "Docker",
                "priority_category": "High"
            }
        ]
    }

    achievements = {
        "improvement_priorities": {
            "recommendations": [
                {
                    "priority": "MEDIUM",
                    "description": "Improve achievement evidence"
                }
            ]
        }
    }

    result = engine.generate_recommendation_intelligence(
        readiness,
        skill_gaps,
        achievements
    )

    sources = {
        source
        for item in result["recommendations"]
        for source in item["sources"]
    }

    assert sources == {
        "career_readiness",
        "skill_gap_analysis",
        "achievement_intelligence"
    }

    assert result["total_raw_recommendations"] == 3

    assert result["total_unified_recommendations"] == 3


def test_recommendation_priority_distribution():

    readiness = {
        "next_actions": [
            {
                "priority": "HIGH",
                "action": "Action one",
                "skills": []
            },
            {
                "priority": "LOW",
                "action": "Action two",
                "skills": []
            }
        ]
    }

    result = engine.generate_recommendation_intelligence(
        readiness,
        {"skill_gaps": []},
        {"improvement_priorities": {"recommendations": []}}
    )

    distribution = result["priority_distribution"]

    assert distribution["high"] == 1
    assert distribution["low"] == 1
    assert distribution["medium"] == 0


def test_empty_recommendation_sources():

    result = engine.generate_recommendation_intelligence(
        {},
        {},
        {}
    )

    assert result["total_raw_recommendations"] == 0

    assert result["total_unified_recommendations"] == 0

    assert result["duplicate_recommendations_merged"] == 0

    assert result["recommendations"] == []


def test_duplicate_recommendation_count():

    recommendations = [
        {
            "source": "career_readiness",
            "priority": "medium",
            "action": "Develop Docker",
            "skills": ["Docker"],
            "original_details": {}
        },
        {
            "source": "skill_gap_analysis",
            "priority": "high",
            "action": "Develop Docker for target role",
            "skills": ["Docker"],
            "original_details": {}
        },
        {
            "source": "achievement_intelligence",
            "priority": "low",
            "action": "Develop Docker",
            "skills": ["Docker"],
            "original_details": {}
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert len(result) == 1

    assert result[0]["merged_recommendation_count"] == 3


def test_invalid_recommendation_entries_are_ignored():

    recommendations = [
        None,
        {},
        {
            "source": "test",
            "priority": "high",
            "action": "",
            "skills": []
        },
        {
            "source": "test",
            "priority": "high",
            "action": "Valid action",
            "skills": []
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert len(result) == 1

    assert result[0]["action"] == "Valid action"


def test_deduplication_metadata():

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
            "priority": "medium",
            "action": "Develop Docker for the target role",
            "skills": ["Docker"],
            "original_details": {}
        }
    ]

    result = engine.deduplicate_recommendations(
        recommendations
    )

    assert result[0]["deduplication_applied"] is True

    assert result[0]["deduplication_reason"] is not None

    assert result[0]["merged_recommendation_count"] == 2


def test_recommendation_intelligence_has_limitations():

    result = engine.generate_recommendation_intelligence(
        {},
        {},
        {}
    )

    assert len(result["limitations"]) >= 3

    assert result["methodology"]


def test_priority_order_includes_all_supported_levels():

    assert engine.PRIORITY_ORDER["critical"] < engine.PRIORITY_ORDER["high"]

    assert engine.PRIORITY_ORDER["high"] < engine.PRIORITY_ORDER["medium"]

    assert engine.PRIORITY_ORDER["medium"] < engine.PRIORITY_ORDER["low"]

    assert engine.PRIORITY_ORDER["low"] < engine.PRIORITY_ORDER["optional"]