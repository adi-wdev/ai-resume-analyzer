import pytest

from pydantic import ValidationError

from candidate_profile_model import (
    CandidateProfile,
    SkillRecord,
    EvidenceRecord,
    EvidenceSource,
    DetectionMethod,
    AssessmentStatus,
    ProficiencyLevel,
    ProficiencyBasis,
)


def test_create_candidate_profile():

    profile = CandidateProfile(
        candidate_name="Test Candidate",
        target_roles=["Backend Developer"],
    )

    assert profile.schema_version == "1.0"
    assert profile.candidate_name == "Test Candidate"
    assert profile.target_roles == ["Backend Developer"]
    assert profile.skills == []


def test_create_evidence_record():

    evidence = EvidenceRecord(
        text="Developed applications using Java.",
        source=EvidenceSource.RESUME,
        source_section="projects",
        line_number=10,
    )

    assert evidence.text == "Developed applications using Java."
    assert evidence.source == EvidenceSource.RESUME
    assert evidence.line_number == 10


def test_create_detected_skill_without_proficiency():

    skill = SkillRecord(
        name="Java",
        detection_method=DetectionMethod.KEYWORD_MATCH,
    )

    assert skill.name == "Java"
    assert skill.proficiency is None
    assert skill.assessment_status == AssessmentStatus.NOT_ASSESSED


def test_skill_with_evidence():

    evidence = EvidenceRecord(
        text="Developed REST APIs using Java.",
        source=EvidenceSource.RESUME,
        source_section="projects",
    )

    skill = SkillRecord(
        name="Java",
        detection_method=DetectionMethod.KEYWORD_MATCH,
        assessment_status=AssessmentStatus.EVIDENCE_AVAILABLE,
        evidence=[evidence],
    )

    assert len(skill.evidence) == 1


def test_proficiency_requires_basis():

    with pytest.raises(ValidationError):

        SkillRecord(
            name="Java",
            detection_method=DetectionMethod.KEYWORD_MATCH,
            proficiency=ProficiencyLevel.ADVANCED,
        )


def test_proficiency_with_basis():

    skill = SkillRecord(
        name="Java",
        detection_method=DetectionMethod.MANUAL_ENTRY,
        proficiency=ProficiencyLevel.INTERMEDIATE,
        proficiency_basis=ProficiencyBasis.SELF_REPORTED,
    )

    assert skill.proficiency == ProficiencyLevel.INTERMEDIATE


def test_duplicate_skills_rejected():

    java_one = SkillRecord(
        name="Java",
        detection_method=DetectionMethod.KEYWORD_MATCH,
    )

    java_two = SkillRecord(
        name="java",
        detection_method=DetectionMethod.ALIAS_MATCH,
    )

    with pytest.raises(ValidationError):

        CandidateProfile(
            skills=[java_one, java_two]
        )


def test_evidence_status_requires_evidence():

    with pytest.raises(ValidationError):

        SkillRecord(
            name="Python",
            detection_method=DetectionMethod.KEYWORD_MATCH,
            assessment_status=AssessmentStatus.EVIDENCE_AVAILABLE,
        )


def test_duplicate_target_roles_removed():

    profile = CandidateProfile(
        target_roles=[
            "Backend Developer",
            "Backend Developer",
            "Data Analyst",
        ]
    )

    assert profile.target_roles == [
        "Backend Developer",
        "Data Analyst",
    ]


def test_empty_evidence_rejected():

    with pytest.raises(ValidationError):

        EvidenceRecord(
            text="   ",
            source=EvidenceSource.RESUME,
        )