import pytest
from types import SimpleNamespace

import unified_career_intelligence_engine as engine


SAMPLE_RESUME = """
Alex Candidate

SKILLS
Java, Python, SQL, Spring Boot, PostgreSQL, Git, Docker

PROJECTS
Inventory API
Built a REST API using Java, Spring Boot and PostgreSQL.
Implemented database queries and version control with Git.

EDUCATION
B.Tech Computer Science
"""


@pytest.fixture
def mock_engines(monkeypatch):

    legacy_profile = {
        "skills": {
            "technical": [
                "Java",
                "Python",
                "SQL",
                "Spring Boot",
                "PostgreSQL",
                "Git",
            ]
        },
        "projects": [
            {"name": "Inventory API"}
        ],
        "professional_experience": {
            "records": []
        },
        "achievement_quality": {
            "analyzed_statements": []
        },
    }

    structured_profile = SimpleNamespace(
        profile_id="test-profile-001"
    )

    candidate_intelligence = {
        "strengths": [],
        "evidence_gaps": [],
    }

    career_readiness = {
        "target_role": "Backend Developer",
        "readiness_score": 75,
        "readiness_category": "Developing",
        "components": {
            "required_skill_coverage": {
                "explanation": "Required skills detected."
            },
            "supporting_evidence": {
                "explanation": "Some skills have supporting evidence."
            },
        },
        "next_actions": [
            {
                "priority": "high",
                "action": "Strengthen practical backend experience.",
                "skills": ["Spring Boot"],
            }
        ],
    }

    skill_gap_analysis = {
        "target_role": "Backend Developer",
        "total_skill_gaps": 1,
        "skill_gaps": [
            {
                "skill": "Docker",
                "priority": 9,
                "priority_category": "High",
            }
        ],
    }

    achievement_intelligence = {
        "achievement_count": 1,
        "improvement_priorities": {
            "recommendations": [
                {
                    "priority": "HIGH",
                    "title": "Improve evidence",
                    "description": "Add supporting evidence.",
                }
            ]
        },
        "completeness_assessment": None,
        "evidence_analysis": None,
    }

    monkeypatch.setattr(
        engine,
        "generate_candidate_profile",
        lambda *args, **kwargs: legacy_profile,
    )

    monkeypatch.setattr(
        engine,
        "build_candidate_profile",
        lambda *args, **kwargs: structured_profile,
    )

    monkeypatch.setattr(
        engine,
        "generate_candidate_intelligence",
        lambda profile: candidate_intelligence,
    )

    monkeypatch.setattr(
        engine,
        "assess_career_readiness",
        lambda profile, role: career_readiness,
    )

    monkeypatch.setattr(
        engine,
        "analyze_skill_gaps",
        lambda profile, role: skill_gap_analysis,
    )

    monkeypatch.setattr(
        engine,
        "generate_learning_roadmap",
        lambda missing, available: {
            "total_skills_to_learn": len(missing),
            "learning_roadmap": [],
        },
    )

    monkeypatch.setattr(
        engine,
        "run_achievement_intelligence",
        lambda **kwargs: achievement_intelligence,
    )

    return {
        "legacy_profile": legacy_profile,
        "structured_profile": structured_profile,
        "achievement_intelligence": achievement_intelligence,
    }


# ==================================================
# ENGINE IDENTITY
# ==================================================

def test_engine_identity():

    assert engine.ENGINE_NAME == (
        "CareerIQ Unified Career Intelligence"
    )

    assert engine.ENGINE_VERSION == "1.1"


# ==================================================
# INPUT VALIDATION
# ==================================================

def test_rejects_empty_resume():

    with pytest.raises(ValueError):
        engine.generate_unified_career_intelligence(
            "",
            "Backend Developer",
        )


def test_rejects_invalid_resume_type():

    with pytest.raises(ValueError):
        engine.generate_unified_career_intelligence(
            123,
            "Backend Developer",
        )


def test_rejects_unsupported_role():

    with pytest.raises(ValueError):
        engine.generate_unified_career_intelligence(
            SAMPLE_RESUME,
            "Unsupported Role",
        )


def test_rejects_invalid_candidate_name():

    with pytest.raises(ValueError):
        engine.generate_unified_career_intelligence(
            SAMPLE_RESUME,
            "Backend Developer",
            candidate_name=123,
        )


def test_rejects_invalid_achievements_type():

    with pytest.raises(ValueError):
        engine.generate_unified_career_intelligence(
            SAMPLE_RESUME,
            "Backend Developer",
            achievements="Not a list",
        )


def test_rejects_empty_achievement_statement():

    with pytest.raises(ValueError):
        engine.generate_unified_career_intelligence(
            SAMPLE_RESUME,
            "Backend Developer",
            achievements=[""],
        )


def test_rejects_invalid_candidate_facts():

    with pytest.raises(ValueError):
        engine.generate_unified_career_intelligence(
            SAMPLE_RESUME,
            "Backend Developer",
            candidate_facts=[],
        )


# ==================================================
# SUMMARY TESTS
# ==================================================

def test_generates_intelligence_summary():

    readiness = {
        "target_role": "Backend Developer",
        "readiness_score": 75,
        "readiness_category": "Developing",
        "components": {},
        "next_actions": [],
    }

    skill_gaps = {
        "total_skill_gaps": 1,
        "skill_gaps": [],
    }

    achievements = {
        "achievement_count": 2,
        "improvement_priorities": {
            "recommendations": []
        },
    }

    result = engine.generate_intelligence_summary(
        readiness,
        skill_gaps,
        achievements,
    )

    assert result["target_role"] == "Backend Developer"
    assert result["readiness_score"] == 75
    assert result["readiness_category"] == "Developing"
    assert isinstance(result["prioritized_actions"], list)


def test_prioritizes_high_priority_actions_first():

    readiness = {
        "target_role": "Backend Developer",
        "readiness_score": 60,
        "readiness_category": "Developing",
        "components": {},
        "next_actions": [
            {
                "priority": "low",
                "action": "Low priority action",
            },
            {
                "priority": "high",
                "action": "High priority action",
            },
        ],
    }

    skill_gaps = {
        "total_skill_gaps": 0,
        "skill_gaps": [],
    }

    achievements = {
        "achievement_count": 0,
        "improvement_priorities": {
            "recommendations": []
        },
    }

    result = engine.generate_intelligence_summary(
        readiness,
        skill_gaps,
        achievements,
    )

    actions = result["prioritized_actions"]

    assert actions[0]["priority"] == "high"
    assert actions[1]["priority"] == "low"


# ==================================================
# INTEGRATION ORCHESTRATION TESTS
# ==================================================

def test_generates_unified_report(mock_engines):

    result = engine.generate_unified_career_intelligence(
        SAMPLE_RESUME,
        "Backend Developer",
        candidate_name="Alex Candidate",
    )

    assert result["engine"] == engine.ENGINE_NAME
    assert result["engine_version"] == engine.ENGINE_VERSION

    assert "candidate_overview" in result
    assert "candidate_intelligence" in result
    assert "career_readiness" in result
    assert "skill_gap_analysis" in result
    assert "achievement_intelligence" in result
    assert "career_development_plan" in result
    assert "career_explanations" in result
    assert "unified_development_strategy" in result

    assert "missing_skills" in result["career_explanations"]
    assert "weak_evidence_skills" in result["career_explanations"]

    assert "skill_development_actions" in (
        result["unified_development_strategy"]
    )

    assert "learning_sequence" in (
        result["unified_development_strategy"]
    )

    assert "recommended_actions" in (
        result["unified_development_strategy"]
    )
    assert "intelligence_summary" in result
    assert "trust_and_reliability" in result


def test_candidate_overview_is_generated(mock_engines):

    result = engine.generate_unified_career_intelligence(
        SAMPLE_RESUME,
        "Backend Developer",
        candidate_name="Alex Candidate",
    )

    overview = result["candidate_overview"]

    assert overview["candidate_name"] == "Alex Candidate"
    assert overview["target_role"] == "Backend Developer"
    assert overview["detected_skill_count"] == 6
    assert overview["project_count"] == 1
    assert overview["profile_id"] == "test-profile-001"


def test_passes_achievements_to_achievement_engine(
    mock_engines,
    monkeypatch,
):

    captured = {}

    def fake_achievement_engine(**kwargs):
        captured.update(kwargs)
        return mock_engines["achievement_intelligence"]

    monkeypatch.setattr(
        engine,
        "run_achievement_intelligence",
        fake_achievement_engine,
    )

    achievements = [
        "Improved API response time by 30%"
    ]

    engine.generate_unified_career_intelligence(
        SAMPLE_RESUME,
        "Backend Developer",
        achievements=achievements,
    )

    assert captured["achievements"] == achievements
    assert captured["resume_text"] == SAMPLE_RESUME


def test_passes_candidate_facts_to_achievement_engine(
    mock_engines,
    monkeypatch,
):

    captured = {}

    def fake_achievement_engine(**kwargs):
        captured.update(kwargs)
        return mock_engines["achievement_intelligence"]

    monkeypatch.setattr(
        engine,
        "run_achievement_intelligence",
        fake_achievement_engine,
    )

    facts = {
        "action": "Improved",
        "technology": "Java",
        "problem": "Slow API responses",
        "impact": "Reduced response time",
        "scope": "Inventory API",
        "evidence": "Performance measurements",
    }

    engine.generate_unified_career_intelligence(
        SAMPLE_RESUME,
        "Backend Developer",
        achievements=["Improved API performance"],
        candidate_facts=facts,
    )

    assert captured["candidate_facts"] == facts


# ==================================================
# TRUST AND RELIABILITY
# ==================================================

def test_preserves_trust_disclosures(mock_engines):

    result = engine.generate_unified_career_intelligence(
        SAMPLE_RESUME,
        "Backend Developer",
    )


    trust = result["trust_and_reliability"]

    assert trust["independently_verified"] is False
    assert trust["human_review_required"] is True
    assert trust["accuracy_notice"]

    assert len(trust["limitations"]) >= 4