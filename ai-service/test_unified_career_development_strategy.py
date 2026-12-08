import unified_career_intelligence_engine as engine


def sample_career_explanations():

    return {
        "target_role": "Backend Developer",

        "missing_skills": [
            "Docker",
            "AWS"
        ],

        "weak_evidence_skills": [
            "SQL"
        ],

        "supported_skills": [
            "Java",
            "Python"
        ],

        "candidate_strengths": [
            "Java",
            "Python"
        ]
    }


def sample_development_plan():

    return {
        "total_skills_to_learn": 2,

        "total_estimated_hours": 40,

        "learning_roadmap": [

            {
                "step": 1,
                "skill": "Docker",
                "prerequisites": ["Linux"],
                "difficulty": "Intermediate",
                "estimated_hours": 20,
                "learning_objectives": [
                    "Understand containers"
                ],
                "practical_project": "Containerize a REST API",
                "completion_milestones": [
                    "Build a Docker image"
                ]
            },

            {
                "step": 2,
                "skill": "AWS",
                "prerequisites": ["Docker"],
                "difficulty": "Advanced",
                "estimated_hours": 20,
                "learning_objectives": [
                    "Understand cloud deployment"
                ],
                "practical_project": "Deploy an API to AWS",
                "completion_milestones": [
                    "Deploy an application"
                ]
            }
        ]
    }


def sample_recommendation_intelligence():

    return {
        "recommendations": [

            {
                "action": "Develop Docker",
                "priority": "high",
                "priority_score": 85,
                "sources": ["skill_gap_analysis"],
                "skills": ["Docker"],
                "original_details": []
            },

            {
                "action": "Strengthen SQL evidence",
                "priority": "medium",
                "priority_score": 65,
                "sources": ["career_readiness"],
                "skills": ["SQL"],
                "original_details": []
            }
        ]
    }


def test_career_explanations_separate_skill_categories():

    readiness = {
        "target_role": "Backend Developer",
        "readiness_score": 70,
        "readiness_category": "Developing",

        "components": {
            "required_skill_coverage": {
                "missing_skills": ["Docker"],
                "explanation": "Most required skills detected."
            },

            "supporting_evidence": {
                "supported_skills": ["Java"],
                "weak_or_unverified_skills": ["SQL"],
                "explanation": "Some skills need stronger evidence."
            },

            "project_relevance": {
                "explanation": "Projects show relevant experience."
            },

            "experience_relevance": {
                "explanation": "Experience information is limited."
            }
        }
    }

    skill_gaps = {
        "skill_gaps": [
            {"skill": "Docker"}
        ]
    }

    candidate_intelligence = {
        "candidate_strengths": [
            {"skill": "Java"}
        ]
    }

    result = engine.generate_career_explanations(
        readiness,
        skill_gaps,
        candidate_intelligence
    )

    assert result["missing_skills"] == ["Docker"]

    assert result["weak_evidence_skills"] == ["SQL"]

    assert result["supported_skills"] == ["Java"]

    assert result["candidate_strengths"] == ["Java"]


def test_career_explanations_include_readiness_information():

    readiness = {
        "target_role": "Backend Developer",
        "readiness_score": 75,
        "readiness_category": "Developing",
        "components": {}
    }

    result = engine.generate_career_explanations(
        readiness,
        {},
        {}
    )

    assert result["readiness_overview"]["score"] == 75

    assert (
        result["readiness_overview"]["category"]
        == "Developing"
    )

    assert result["target_role"] == "Backend Developer"


def test_career_explanations_include_skill_evidence_details():

    readiness = {
        "target_role": "Backend Developer",

        "components": {
            "required_skill_coverage": {
                "missing_skills": []
            },

            "supporting_evidence": {
                "supported_skills": ["Java"],
                "weak_or_unverified_skills": []
            }
        }
    }

    candidate_intelligence = {
        "skill_intelligence": [
            {
                "skill": "Java",
                "evidence_count": 3,
                "positive_evidence_count": 3,
                "negative_evidence_count": 0,
                "has_mixed_evidence": False,
                "evidence_assessment": "practical_evidence"
            }
        ]
    }

    result = engine.generate_career_explanations(
        readiness,
        {},
        candidate_intelligence
    )

    assert len(result["skill_evidence_details"]) == 1

    evidence = result["skill_evidence_details"][0]

    assert evidence["skill"] == "Java"

    assert evidence["evidence_assessment"] == "practical_evidence"


def test_career_explanations_handle_empty_inputs():

    result = engine.generate_career_explanations(
        {},
        {},
        {}
    )

    assert result["missing_skills"] == []

    assert result["weak_evidence_skills"] == []

    assert result["supported_skills"] == []

    assert result["candidate_strengths"] == []

    assert isinstance(result["key_observations"], list)


def test_development_strategy_connects_roadmap_to_skills():

    result = engine.generate_unified_development_strategy(
        sample_career_explanations(),
        sample_development_plan(),
        sample_recommendation_intelligence()
    )

    assert result["target_role"] == "Backend Developer"

    assert len(result["skill_development_actions"]) == 3

    docker_action = next(
        item
        for item in result["skill_development_actions"]
        if item["skill"] == "Docker"
    )

    assert docker_action["development_type"] == "skill_acquisition"

    assert docker_action["learning_step"] == 1

    assert docker_action["practical_project"] == (
        "Containerize a REST API"
    )


def test_development_strategy_distinguishes_weak_evidence():

    result = engine.generate_unified_development_strategy(
        sample_career_explanations(),
        sample_development_plan(),
        sample_recommendation_intelligence()
    )

    sql_action = next(
        item
        for item in result["skill_development_actions"]
        if item["skill"] == "SQL"
    )

    assert sql_action["development_type"] == "evidence_strengthening"


def test_development_strategy_preserves_prerequisites():

    result = engine.generate_unified_development_strategy(
        sample_career_explanations(),
        sample_development_plan(),
        sample_recommendation_intelligence()
    )

    docker_action = next(
        item
        for item in result["skill_development_actions"]
        if item["skill"] == "Docker"
    )

    assert docker_action["prerequisites"] == ["Linux"]


def test_development_strategy_connects_recommendations():

    result = engine.generate_unified_development_strategy(
        sample_career_explanations(),
        sample_development_plan(),
        sample_recommendation_intelligence()
    )

    docker_recommendation = next(
        item
        for item in result["recommended_actions"]
        if "Docker" in item["related_skills"]
    )

    assert docker_recommendation["priority_score"] == 85

    assert len(
        docker_recommendation["related_roadmap_steps"]
    ) == 1


def test_development_strategy_calculates_summary():

    result = engine.generate_unified_development_strategy(
        sample_career_explanations(),
        sample_development_plan(),
        sample_recommendation_intelligence()
    )

    summary = result["development_summary"]

    assert summary["missing_skill_count"] == 2

    assert summary["weak_evidence_skill_count"] == 1

    assert summary["supported_skill_count"] == 2

    assert summary["roadmap_skill_count"] == 2

    assert summary["estimated_learning_hours"] == 40


def test_development_strategy_handles_empty_inputs():

    result = engine.generate_unified_development_strategy(
        {},
        {},
        {}
    )

    assert result["skill_development_actions"] == []

    assert result["learning_sequence"] == []

    assert result["recommended_actions"] == []

    assert result["development_summary"]["missing_skill_count"] == 0


def test_development_strategy_preserves_learning_sequence():

    result = engine.generate_unified_development_strategy(
        sample_career_explanations(),
        sample_development_plan(),
        sample_recommendation_intelligence()
    )

    sequence = result["learning_sequence"]

    assert len(sequence) == 2

    assert sequence[0]["skill"] == "Docker"

    assert sequence[1]["skill"] == "AWS"


def test_explanation_and_strategy_disclose_limitations():

    explanations = engine.generate_career_explanations(
        {},
        {},
        {}
    )

    strategy = engine.generate_unified_development_strategy(
        {},
        {},
        {}
    )

    assert len(explanations["limitations"]) >= 3

    assert len(strategy["limitations"]) >= 3