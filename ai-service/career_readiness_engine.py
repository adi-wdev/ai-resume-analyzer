"""Explainable, role-specific career readiness assessment.

This is a resume-evidence estimate, not a hiring prediction or proficiency test.
"""
from career_recommender import ROLE_PROFILES

SIGNAL_SCORES = {
    "leadership": 100,
    "professional": 90,
    "practical": 75,
    "academic": 60,
    "developing": 30,
    "low": 15,
    "unclear": 10,
    "negative": 0,
}


def _normalize(values):
    return {str(value).casefold() for value in values if value}


def _best_evidence_score(items):
    if not items:
        return 0
    return max(
        SIGNAL_SCORES.get(item.get("signal_strength", "unclear"), 10)
        for item in items
    )


def _extraction_status(section_lines, extracted_records):
    """Distinguish an absent section from a section the parser couldn't structure."""
    if not section_lines:
        return "not_provided"
    if extracted_records:
        return "extracted"
    return "present_but_unrecognized"


def assess_career_readiness(profile, target_role):
    """Assess resume evidence against one supported target role."""
    if not isinstance(profile, dict):
        raise TypeError("profile must be a dictionary.")
    if target_role not in ROLE_PROFILES:
        raise ValueError(f"Unknown career path: {target_role}")

    required = ROLE_PROFILES[target_role]["required_skills"]
    skills = profile.get("skills", {}).get("technical", [])
    skill_lookup = {str(skill).casefold(): skill for skill in skills}
    classified = profile.get("classified_skill_evidence", {})
    evidence_lookup = {
        str(skill).casefold(): items for skill, items in classified.items()
    }

    matched = [skill for skill in required if skill.casefold() in skill_lookup]
    missing = [skill for skill in required if skill.casefold() not in skill_lookup]
    supported, weak_or_unverified, evidence_points = [], [], []

    for skill in required:
        items = evidence_lookup.get(skill.casefold(), [])
        evidence_score = _best_evidence_score(items)
        evidence_points.append(evidence_score)
        if evidence_score >= 60:
            supported.append(skill)
        elif skill.casefold() in skill_lookup:
            weak_or_unverified.append(skill)

    skill_coverage = round(len(matched) / len(required) * 100, 2) if required else 0
    evidence_quality = round(sum(evidence_points) / len(required), 2) if required else 0

    projects = profile.get("projects", []) or []
    project_skill_set = set()
    for project in projects:
        project_skill_set.update(_normalize(project.get("technologies", [])))
    project_matches = [skill for skill in required if skill.casefold() in project_skill_set]
    project_coverage = round(len(project_matches) / len(required) * 100, 2) if required else 0

    experience_records = profile.get("professional_experience", {}).get("records", []) or []
    experience_skill_set = set()
    for record in experience_records:
        source = " ".join([
            str(record.get("source_text", "")),
            *[str(x) for x in record.get("responsibilities", [])],
            *[str(x) for x in record.get("achievements", [])],
        ]).casefold()
        experience_skill_set.update(
            skill.casefold() for skill in required if skill.casefold() in source
        )
    experience_matches = [skill for skill in required if skill.casefold() in experience_skill_set]
    experience_coverage = round(len(experience_matches) / len(required) * 100, 2) if required else 0

    sections = profile.get("resume_sections", {}) or {}
    project_status = _extraction_status(sections.get("projects", []), projects)
    experience_status = _extraction_status(sections.get("experience", []), experience_records)

    components = {
        "required_skill_coverage": {
            "score": skill_coverage, "weight": 45,
            "matched": matched, "missing": missing,
            "explanation": f"{len(matched)} of {len(required)} role skills were detected.",
        },
        "supporting_evidence": {
            "score": evidence_quality, "weight": 30,
            "supported_skills": supported,
            "weak_or_unverified_skills": weak_or_unverified,
            "explanation": f"{len(supported)} required skills have academic or stronger evidence.",
        },
        "project_relevance": {
            "score": project_coverage, "weight": 15,
            "matched_skills": project_matches,
            "project_count": len(projects),
            "explanation": f"Projects contain extracted technologies matching {len(project_matches)} required skills.",
        },
        "experience_relevance": {
            "score": experience_coverage, "weight": 10,
            "matched_skills": experience_matches,
            "experience_record_count": len(experience_records),
            "explanation": f"Experience records contain text matching {len(experience_matches)} required skills.",
        },
    }

    score = round(sum(item["score"] * item["weight"] for item in components.values()) / 100, 2)
    if score >= 80:
        category = "Strong evidence of role alignment"
    elif score >= 60:
        category = "Promising role alignment"
    elif score >= 40:
        category = "Developing role alignment"
    else:
        category = "Early role alignment"

    extraction_diagnostics = {
        "projects": {
            "status": project_status,
            "extracted_count": len(projects),
            "message": (
                "Project details were extracted."
                if project_status == "extracted" else
                "A projects section exists, but no project record could be structured. Add a project title or action-led description."
                if project_status == "present_but_unrecognized" else
                "No projects section was detected in the resume."
            ),
        },
        "experience": {
            "status": experience_status,
            "extracted_count": len(experience_records),
            "message": (
                "Experience records were extracted."
                if experience_status == "extracted" else
                "An experience section exists, but its entries did not match supported role/company formats. Use a header such as 'Role | Company' or 'Role at Company'."
                if experience_status == "present_but_unrecognized" else
                "No experience section was detected. This is not treated as proof that the candidate has no experience."
            ),
        },
    }

    actions = []
    if missing:
        actions.append({"priority": "high", "action": "Develop missing role skills", "skills": missing})
    if weak_or_unverified:
        actions.append({"priority": "high", "action": "Add concrete project or experience evidence for detected skills", "skills": weak_or_unverified})
    if project_status == "not_provided":
        actions.append({"priority": "medium", "action": "Add a relevant project demonstrating one or more target-role skills", "skills": []})
    elif project_status == "present_but_unrecognized":
        actions.append({"priority": "medium", "action": "Clarify project titles and descriptions so project evidence can be extracted", "skills": []})
    if experience_status == "not_provided":
        actions.append({"priority": "medium", "action": "Add relevant internship, employment, or practical experience if available", "skills": []})
    elif experience_status == "present_but_unrecognized":
        actions.append({"priority": "medium", "action": "Format experience entries with a recognizable role and organization header", "skills": []})

    return {
        "engine": "CareerIQ Career Readiness Intelligence",
        "engine_version": "1.1",
        "target_role": target_role,
        "readiness_score": score,
        "readiness_category": category,
        "components": components,
        "extraction_diagnostics": extraction_diagnostics,
        "next_actions": actions,
        "scoring_method": {
            "required_skill_coverage": 45,
            "supporting_evidence": 30,
            "project_relevance": 15,
            "experience_relevance": 10,
        },
        "limitations": [
            "This is a heuristic assessment of information extracted from the resume.",
            "A detected skill or resume statement does not prove proficiency.",
            "Resume statements are not independently verified.",
            "The score is not a hiring probability or guarantee of job readiness.",
            "Missing or unrecognized resume sections may lower the assessment even when the candidate has relevant abilities.",
        ],
    }
