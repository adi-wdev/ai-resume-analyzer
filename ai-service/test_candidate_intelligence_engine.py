import pytest

from candidate_profile_builder import build_candidate_profile

from candidate_intelligence_engine import (
    analyze_skill_intelligence,
    identify_candidate_strengths,
    identify_evidence_gaps,
    calculate_profile_coverage,
    generate_candidate_intelligence,
)


def test_practical_skill_evidence():

    profile = build_candidate_profile(
        "PROJECTS\nDeveloped backend applications using Java."
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    result = analyze_skill_intelligence(java)

    assert result["evidence_assessment"] == "practical_evidence"
    assert result["evidence_count"] >= 1


def test_learning_evidence():

    profile = build_candidate_profile(
        "Currently learning Python."
    )

    python = next(
        skill for skill in profile.skills
        if skill.name == "Python"
    )

    result = analyze_skill_intelligence(python)

    assert result["evidence_assessment"] == "learning_evidence"


def test_interest_evidence():

    profile = build_candidate_profile(
        "Interested in learning Java."
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    result = analyze_skill_intelligence(java)

    assert result["evidence_assessment"] == "weak_context"


def test_negative_evidence():

    profile = build_candidate_profile(
        "I have no experience with Java."
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    result = analyze_skill_intelligence(java)

    assert result["evidence_assessment"] == "negative_evidence_only"


def test_no_evidence():

    from candidate_profile_model import (
        SkillRecord,
        DetectionMethod,
    )

    skill = SkillRecord(
        name="Java",
        detection_method=DetectionMethod.KEYWORD_MATCH,
    )

    result = analyze_skill_intelligence(skill)

    assert result["evidence_count"] == 0
    assert result["evidence_assessment"] == "no_evidence"


def test_candidate_strength_identification():

    profile = build_candidate_profile(
        "PROJECTS\nBuilt backend applications using Python."
    )

    analyses = [
        analyze_skill_intelligence(skill)
        for skill in profile.skills
    ]

    strengths = identify_candidate_strengths(analyses)

    assert any(
        item["skill"] == "Python"
        for item in strengths
    )


def test_evidence_gap_identification():

    profile = build_candidate_profile(
        "Interested in learning Java."
    )

    analyses = [
        analyze_skill_intelligence(skill)
        for skill in profile.skills
    ]

    gaps = identify_evidence_gaps(analyses)

    assert any(
        item["skill"] == "Java"
        for item in gaps
    )


def test_profile_coverage():

    profile = build_candidate_profile(
        """
        PROJECTS
        Developed applications using Java.

        SKILLS
        Python
        """
    )

    result = calculate_profile_coverage(profile)

    assert result["total_skills"] == 2
    assert result["skills_with_evidence"] == 2
    assert result["coverage_percentage"] == 100.0


def test_empty_profile_coverage():

    profile = build_candidate_profile(
        "Reading books and playing football."
    )

    result = calculate_profile_coverage(profile)

    assert result["total_skills"] == 0
    assert result["coverage_percentage"] is None


def test_full_candidate_intelligence():

    profile = build_candidate_profile(
        """
        PROJECTS
        Developed REST APIs using Java.

        SKILLS
        Python
        """
    )

    result = generate_candidate_intelligence(profile)

    assert result["engine_version"] == "2.1"

    assert "skill_intelligence" in result
    assert "candidate_strengths" in result
    assert "evidence_gaps" in result
    assert "profile_coverage" in result
    assert "assessment_limitations" in result


def test_invalid_profile_rejected():

    with pytest.raises(TypeError):

        generate_candidate_intelligence(
            {"skills": []}
        )

def test_unclear_skill_mention_is_not_candidate_strength():

    profile = build_candidate_profile(
        "SKILLS\nJava, Python, SQL"
    )

    analyses = [
        analyze_skill_intelligence(skill)
        for skill in profile.skills
    ]

    strengths = identify_candidate_strengths(analyses)

    assert strengths == []


def test_meaningful_evidence_is_separated_from_unclear_mentions():

    profile = build_candidate_profile(
        """
        PROJECTS
        Developed backend applications using Java.

        SKILLS
        Python
        """
    )

    result = generate_candidate_intelligence(profile)

    coverage = result["profile_coverage"]

    assert "detection_coverage" in coverage
    assert "meaningful_evidence_coverage" in coverage
    assert "practical_evidence_coverage" in coverage


def test_mixed_evidence_is_preserved():

    profile = build_candidate_profile(
        """
        PROJECTS
        Developed applications using Java.

        EXPERIENCE
        No professional experience with Java.
        """
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    result = analyze_skill_intelligence(java)

    assert result["evidence_count"] >= 2
    assert "evidence_distribution" in result


def test_interest_evidence_does_not_count_as_practical_strength():

    profile = build_candidate_profile(
        "Interested in learning Java."
    )

    analyses = [
        analyze_skill_intelligence(skill)
        for skill in profile.skills
    ]

    strengths = identify_candidate_strengths(analyses)

    assert strengths == []

def test_learning_evidence_does_not_count_as_meaningful_coverage():

    profile = build_candidate_profile(
        "Currently learning Python."
    )

    result = generate_candidate_intelligence(profile)

    coverage = result["profile_coverage"]

    assert (
        coverage["meaningful_evidence_coverage"]["skills_with_evidence"]
        == 0
    )


def test_mixed_evidence_is_not_an_unqualified_strength():

    profile = build_candidate_profile(
        """
        PROJECTS
        Developed applications using Java.

        EXPERIENCE
        No professional experience with Java.
        """
    )

    analyses = [
        analyze_skill_intelligence(skill)
        for skill in profile.skills
    ]

    strengths = identify_candidate_strengths(analyses)

    java = next(
        item for item in analyses
        if item["skill"] == "Java"
    )

    assert java["has_mixed_evidence"] is True

    assert not any(
        item["skill"] == "Java"
        for item in strengths
    )


def test_coursework_counts_as_meaningful_but_not_practical_evidence():

    profile = build_candidate_profile(
        "Completed academic coursework in Python."
    )

    result = generate_candidate_intelligence(profile)

    coverage = result["profile_coverage"]

    assert (
        coverage["meaningful_evidence_coverage"]["skills_with_evidence"]
        == 1
    )

    assert (
        coverage["practical_evidence_coverage"]["skills_with_practical_evidence"]
        == 0
    )



def test_skill_intelligence_exposes_original_supporting_evidence():

    profile = build_candidate_profile(
        "PROJECTS\nDeveloped REST APIs using Java."
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    result = analyze_skill_intelligence(java)

    assert result["supporting_evidence"]
    evidence = result["supporting_evidence"][0]
    assert evidence["text"] == java.evidence[0].text
    assert evidence["source"] == "resume"
    assert evidence["source_section"] is not None
    assert evidence["line_number"] is not None
    assert evidence["signal_strength"] == "practical"
    assert result["negative_evidence"] == []


def test_negative_evidence_is_returned_separately():

    profile = build_candidate_profile(
        "No professional experience with Java."
    )

    java = next(
        skill for skill in profile.skills
        if skill.name == "Java"
    )

    result = analyze_skill_intelligence(java)

    assert result["supporting_evidence"] == []
    assert len(result["negative_evidence"]) == 1
    assert result["negative_evidence"][0]["signal_strength"] == "negative"
    assert "No professional experience" in result["negative_evidence"][0]["text"]


def test_candidate_strength_includes_its_supporting_statements():

    profile = build_candidate_profile(
        "PROJECTS\nBuilt backend applications using Python."
    )

    analyses = [
        analyze_skill_intelligence(skill)
        for skill in profile.skills
    ]

    strengths = identify_candidate_strengths(analyses)
    python_strength = next(
        item for item in strengths
        if item["skill"] == "Python"
    )

    assert python_strength["supporting_evidence_count"] >= 1
    assert python_strength["supporting_evidence"]
    assert all(
        item["signal_strength"] in {"practical", "professional", "leadership"}
        for item in python_strength["supporting_evidence"]
    )


def test_learning_context_is_preserved_without_becoming_strength_evidence():

    profile = build_candidate_profile("Currently learning Python.")
    python = next(
        skill for skill in profile.skills
        if skill.name == "Python"
    )

    result = analyze_skill_intelligence(python)

    assert result["supporting_evidence"][0]["signal_strength"] == "developing"
    assert result["negative_evidence"] == []
    assert identify_candidate_strengths([result]) == []
