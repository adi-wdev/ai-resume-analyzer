from candidate_profile_model import (
    CandidateProfile,
    SkillRecord,
    EvidenceRecord,
    EvidenceSource,
    DetectionMethod,
    AssessmentStatus,
)

from skill_extractor import extract_skills
from evidence_extractor import extract_skill_evidence
from evidence_classifier import classify_skill_evidence
from resume_section_parser import parse_resume_sections


def normalize_text(text):
    """Normalize whitespace and casing for reliable text comparison."""
    return " ".join(text.split()).casefold()


def find_evidence_location(evidence_line, resume_text, sections):
    """
    Find the original section and line number containing an evidence sentence.

    Returns:
        tuple: (section_name, line_number)
    """
    normalized_evidence = normalize_text(evidence_line)

    if not normalized_evidence:
        return None, None

    section_by_line = {}

    for section_name, lines in sections.items():
        if not isinstance(lines, list):
            continue

        for line in lines:
            if isinstance(line, str):
                section_by_line.setdefault(
                    normalize_text(line),
                    section_name,
                )

    for line_number, original_line in enumerate(
        resume_text.splitlines(),
        start=1,
    ):
        normalized_original = normalize_text(original_line)

        if normalized_evidence in normalized_original:
            section = section_by_line.get(normalized_original)
            return section, line_number

    return None, None


def find_evidence_section(evidence_line, sections):
    """Find the section containing an evidence sentence."""
    normalized_evidence = normalize_text(evidence_line)

    for section_name, lines in sections.items():
        if not isinstance(lines, list):
            continue

        for line in lines:
            if not isinstance(line, str):
                continue

            if normalized_evidence in normalize_text(line):
                return section_name

    return None

def determine_assessment_status(evidence_records):
    """
    Determine assessment status from the quality and consistency
    of the available evidence.

    Skill mentions, interest, and learning do not independently
    demonstrate applied capability.
    """

    if not evidence_records:
        return AssessmentStatus.NOT_ASSESSED

    positive_evidence_types = {
        "leadership",
        "work_experience",
        "project_experience",
        "practical_exposure",
        "coursework",
    }

    has_positive_evidence = any(
        record.evidence_type in positive_evidence_types
        for record in evidence_records
    )

    has_negative_evidence = any(
        record.evidence_type == "negative"
        for record in evidence_records
    )

    # Conflicting evidence requires human interpretation.
    if has_positive_evidence and has_negative_evidence:
        return AssessmentStatus.HUMAN_REVIEW_REQUIRED

    # Applied or academic evidence is available.
    if has_positive_evidence:
        return AssessmentStatus.EVIDENCE_AVAILABLE

    # Mentions, interest, learning, or negative-only evidence
    # are insufficient to establish applied capability.
    return AssessmentStatus.INSUFFICIENT_EVIDENCE

def build_candidate_profile(
    resume_text,
    candidate_name=None,
    target_roles=None,
):
    if not isinstance(resume_text, str):
        raise ValueError("Resume text must be a string.")

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    sections = parse_resume_sections(resume_text)

    detected_skills = extract_skills(resume_text)

    extracted_evidence = extract_skill_evidence(resume_text)

    classified_evidence = classify_skill_evidence(
        extracted_evidence
    )

    skill_records = []

    for skill_name in detected_skills:

        skill_evidence = classified_evidence.get(
            skill_name,
            [],
        )

        evidence_records = []

        for item in skill_evidence:

            evidence_line = item["line"]

            section, line_number = find_evidence_location(
                evidence_line,
                resume_text,
                sections,
            )

            evidence_records.append(
                EvidenceRecord(
                    text=evidence_line,
                    source=EvidenceSource.RESUME,
                    source_section=section,
                    line_number=line_number,
                    evidence_type=item["evidence_type"],
                    signal_strength=item["signal_strength"],
                    explanation=item["explanation"],
                )
            )

        assessment_status = determine_assessment_status(
            evidence_records
        )

        skill_records.append(
            SkillRecord(
                name=skill_name,
                detection_method=DetectionMethod.ALIAS_MATCH,
                assessment_status=assessment_status,
                evidence=evidence_records,
                proficiency=None,
                proficiency_basis=None,
            )
        )

    profile = CandidateProfile(
        candidate_name=candidate_name,
        target_roles=target_roles or [],
        skills=skill_records,
    )

    return profile