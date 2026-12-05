import pytest
from career_readiness_engine import assess_career_readiness


def profile(skills=None, evidence=None, projects=None, experience=None, sections=None):
    return {
        "skills": {"technical": skills or []},
        "classified_skill_evidence": evidence or {},
        "projects": projects or [],
        "professional_experience": {"records": experience or []},
        "resume_sections": sections or {},
    }


def test_empty_profile_returns_low_explainable_assessment():
    result = assess_career_readiness(profile(), "Backend Developer")
    assert result["readiness_score"] == 0
    assert result["components"]["required_skill_coverage"]["missing"]
    assert result["next_actions"]


def test_full_skill_and_evidence_coverage_scores_high():
    required = ["Java", "Python", "SQL", "Spring Boot", "PostgreSQL", "Git", "Docker"]
    evidence = {skill: [{"signal_strength": "practical"}] for skill in required}
    result = assess_career_readiness(profile(
        skills=required, evidence=evidence,
        projects=[{"technologies": required}],
        experience=[{"source_text": "Used Java Python SQL Spring Boot PostgreSQL Git Docker"}]
    ), "Backend Developer")
    assert result["readiness_score"] == 92.5
    assert result["components"]["supporting_evidence"]["supported_skills"] == required


def test_detected_skills_without_evidence_are_not_treated_as_supported():
    result = assess_career_readiness(profile(skills=["Java", "Python"]), "Backend Developer")
    assert result["components"]["required_skill_coverage"]["score"] > 0
    assert result["components"]["supporting_evidence"]["score"] == 0
    assert "Java" in result["components"]["supporting_evidence"]["weak_or_unverified_skills"]


def test_learning_evidence_does_not_count_as_supported():
    result = assess_career_readiness(profile(
        skills=["Java"], evidence={"Java": [{"signal_strength": "developing"}]}
    ), "Backend Developer")
    assert "Java" not in result["components"]["supporting_evidence"]["supported_skills"]


def test_unknown_role_raises_value_error():
    with pytest.raises(ValueError):
        assess_career_readiness(profile(), "Astronaut")


def test_invalid_profile_type_raises_type_error():
    with pytest.raises(TypeError):
        assess_career_readiness([], "Backend Developer")


def test_missing_experience_section_is_not_claimed_as_no_experience():
    result = assess_career_readiness(profile(), "Backend Developer")
    diagnostic = result["extraction_diagnostics"]["experience"]
    assert diagnostic["status"] == "not_provided"
    assert "not treated as proof" in diagnostic["message"]


def test_unrecognized_experience_section_is_distinguished():
    result = assess_career_readiness(profile(
        sections={"experience": ["Worked on backend development using Java."]}
    ), "Backend Developer")
    diagnostic = result["extraction_diagnostics"]["experience"]
    assert diagnostic["status"] == "present_but_unrecognized"
    assert any("recognizable role" in action["action"] for action in result["next_actions"])


def test_project_section_presence_and_extraction_are_reported():
    result = assess_career_readiness(profile(
        projects=[{"project_name": "Project (title not specified)", "technologies": ["Java"]}],
        sections={"projects": ["Developed an API using Java."]}
    ), "Backend Developer")
    diagnostic = result["extraction_diagnostics"]["projects"]
    assert diagnostic["status"] == "extracted"
    assert diagnostic["extracted_count"] == 1
