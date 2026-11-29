from skill_extractor import extract_skills, categorize_skills
from evidence_extractor import extract_skill_evidence
from ats_checker import check_ats_compatibility
from evidence_classifier import classify_skill_evidence
from resume_section_parser import parse_resume_sections
from project_extractor import extract_projects
from education_extractor import extract_education
from experience_extractor import extract_experience
from experience_calculator import calculate_total_experience

def generate_candidate_profile(resume_text):

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    # Step 1: Parse resume sections
    resume_sections = parse_resume_sections(resume_text)
    education = extract_education(resume_sections)
    # Extract structured project information
    projects = extract_projects(resume_sections)
    experience = extract_experience(resume_sections)

    experience_summary = calculate_total_experience(experience)

    # Step 2: Extract technical skills
    skills = extract_skills(resume_text)

    # Step 3: Categorize skills
    categories = categorize_skills(skills)

    # Step 4: Extract supporting evidence
    evidence = extract_skill_evidence(resume_text)
    classified_evidence = classify_skill_evidence(evidence)

    # Step 5: Perform ATS analysis
    ats_result = check_ats_compatibility(resume_text)

    # Step 6: Calculate evidence statistics
    total_evidence_items = sum(
        len(lines)
        for lines in evidence.values()
    )

    # Step 7: Generate structured profile
    profile = {
        "profile_version": "1.0",
        "profile_status": "generated",

        "resume_sections": resume_sections,
        "education": education,
        "projects": projects,
        "professional_experience": {
            "records": experience,
            "summary": experience_summary
        },

        "skills": {
            "technical": skills,
            "categories": categories
        },

        "skill_evidence": evidence,
        "classified_skill_evidence": classified_evidence,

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