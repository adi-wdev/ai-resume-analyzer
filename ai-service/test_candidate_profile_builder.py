import pytest

from candidate_profile_builder import build_candidate_profile

from candidate_profile_model import (
    AssessmentStatus,
    EvidenceSource,
)


def test_build_candidate_profile():

    resume = """
    EDUCATION
    B.Tech Computer Science

    SKILLS
    Java, Python, SQL

    PROJECTS
    Developed backend applications using Java.
    Built data analysis projects using Python.
    """

    profile = build_candidate_profile(
        resume,
        candidate_name="Test Candidate",
        target_roles=["Backend Developer"],
    )

    assert profile.candidate_name == "Test Candidate"

    skill_names = [
        skill.name for skill in profile.skills
    ]

    assert "Java" in skill_names
    assert "Python" in skill_names
    assert "SQL" in skill_names


def test_skill_evidence_is_preserved():

    resume = """
    PROJECTS
    Developed REST APIs using Java.
    """

    profile = build_candidate_profile(resume)

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    assert len(java.evidence) > 0

    assert java.evidence[0].source == EvidenceSource.RESUME

    assert java.evidence[0].text == (
        "Developed REST APIs using Java."
    )


def test_evidence_classification_is_preserved():

    resume = """
    PROJECTS
    Developed backend applications using Java.
    """

    profile = build_candidate_profile(resume)

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    assert java.evidence[0].evidence_type == "project_experience"

    assert java.evidence[0].signal_strength == "practical"


def test_proficiency_is_not_automatically_assigned():

    resume = """
    SKILLS
    Java, Python
    """

    profile = build_candidate_profile(resume)

    for skill in profile.skills:

        assert skill.proficiency is None
        assert skill.proficiency_basis is None


def test_candidate_target_roles():

    profile = build_candidate_profile(
        "Experienced in Java.",
        target_roles=[
            "Backend Developer",
            "Data Analyst",
        ],
    )

    assert profile.target_roles == [
        "Backend Developer",
        "Data Analyst",
    ]


def test_empty_resume_rejected():

    with pytest.raises(ValueError):

        build_candidate_profile("")


def test_invalid_resume_type_rejected():

    with pytest.raises(ValueError):

        build_candidate_profile(None)


def test_no_skills_resume():

    resume = """
    EDUCATION
    Bachelor of Technology

    HOBBIES
    Reading books and playing football.
    """

    profile = build_candidate_profile(resume)

    assert profile.skills == []


def test_profile_serialization():

    resume = """
    PROJECTS
    Built applications using Python.
    """

    profile = build_candidate_profile(resume)

    result = profile.model_dump(mode="json")

    assert isinstance(result, dict)

    assert "profile_id" in result
    assert "skills" in result
    assert "created_at" in result

def test_evidence_section_is_correctly_attributed():

    resume = """
    EDUCATION
    B.Tech Computer Science

    PROJECTS
    Developed backend applications using Java.

    EXPERIENCE
    Worked with Python.
    """

    profile = build_candidate_profile(resume)

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    python = next(
        skill for skill in profile.skills
        if skill.name == "Python"
    )

    assert java.evidence[0].source_section == "projects"
    assert python.evidence[0].source_section == "experience"


def test_multiple_sentences_on_one_line_get_correct_section():

    resume = """
    PROJECTS
    Developed backend applications using Java. Built a Python application using FastAPI.
    """

    profile = build_candidate_profile(resume)

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    python = next(
        skill for skill in profile.skills
        if skill.name == "Python"
    )

    assert java.evidence[0].source_section == "projects"
    assert python.evidence[0].source_section == "projects"


def test_evidence_line_number_is_recorded():

    resume = (
        "PROJECTS\n"
        "Developed REST APIs using Java.\n"
    )

    profile = build_candidate_profile(resume)

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    assert java.evidence[0].line_number == 2


def test_multiple_evidence_sentences_share_original_line_number():

    resume = (
        "PROJECTS\n"
        "Developed applications using Java. "
        "Built applications using Python.\n"
    )

    profile = build_candidate_profile(resume)

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    python = next(
        skill for skill in profile.skills
        if skill.name == "Python"
    )

    assert java.evidence[0].line_number == 2
    assert python.evidence[0].line_number == 2


def test_skill_mention_has_insufficient_evidence_status():

    profile = build_candidate_profile(
        "SKILLS\nJava, Python, SQL"
    )

    for skill in profile.skills:
        assert (
            skill.assessment_status
            == AssessmentStatus.INSUFFICIENT_EVIDENCE
        )


def test_learning_evidence_has_insufficient_status():

    profile = build_candidate_profile(
        "Currently learning Java."
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    assert (
        java.assessment_status
        == AssessmentStatus.INSUFFICIENT_EVIDENCE
    )

    assert java.evidence[0].evidence_type == "learning"


def test_practical_evidence_has_evidence_available_status():

    profile = build_candidate_profile(
        """
        PROJECTS
        Developed REST APIs using Java.
        """
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    assert (
        java.assessment_status
        == AssessmentStatus.EVIDENCE_AVAILABLE
    )


def test_contradictory_evidence_requires_human_review():

    profile = build_candidate_profile(
        """
        PROJECTS
        Developed applications using Java.

        EXPERIENCE
        No practical experience with Java.
        """
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    assert (
        java.assessment_status
        == AssessmentStatus.HUMAN_REVIEW_REQUIRED
    )


def test_negative_evidence_alone_is_insufficient():

    profile = build_candidate_profile(
        "No practical experience with Python."
    )

    python = next(
        skill for skill in profile.skills
        if skill.name == "Python"
    )

    assert (
        python.assessment_status
        == AssessmentStatus.INSUFFICIENT_EVIDENCE
    )


def test_interest_evidence_is_preserved():

    profile = build_candidate_profile(
        "Interested in learning Python."
    )

    python = next(
        skill for skill in profile.skills
        if skill.name == "Python"
    )

    assert (
        python.assessment_status
        == AssessmentStatus.INSUFFICIENT_EVIDENCE
    )

    assert len(python.evidence) == 1
    assert python.evidence[0].evidence_type == "interest"

def test_no_professional_experience_is_negative_evidence():

    profile = build_candidate_profile(
        "No professional experience with Java."
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    assert java.evidence[0].evidence_type == "negative"
    assert java.evidence[0].signal_strength == "negative"

    assert (
        java.assessment_status
        == AssessmentStatus.INSUFFICIENT_EVIDENCE
    )

