from skill_extractor import extract_skills, categorize_skills
from evidence_extractor import extract_skill_evidence
from ats_checker import check_ats_compatibility


def generate_candidate_profile(resume_text):

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    # Step 1: Extract technical skills
    skills = extract_skills(resume_text)

    # Step 2: Categorize skills
    categories = categorize_skills(skills)

    # Step 3: Extract supporting evidence
    evidence = extract_skill_evidence(resume_text)

    # Step 4: Perform ATS analysis
    ats_result = check_ats_compatibility(resume_text)

    # Step 5: Calculate evidence statistics
    total_evidence_items = sum(
        len(lines)
        for lines in evidence.values()
    )

    # Step 6: Generate structured profile
    profile = {
        "profile_version": "1.0",
        "profile_status": "generated",

        "skills": {
            "technical": skills,
            "categories": categories
        },

        "skill_evidence": evidence,

        "resume_quality": {
            "ats_score": ats_result.get("ats_score", 0),
            "category": ats_result.get("category", "Unknown"),
            "suggestions": ats_result.get("suggestions", [])
        },

        "statistics": {
            "total_skills": len(skills),
            "total_evidence_items": total_evidence_items
        }
    }

    return profile