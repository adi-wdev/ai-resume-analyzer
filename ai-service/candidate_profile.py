from skill_extractor import extract_skills, categorize_skills
from evidence_extractor import extract_skill_evidence
from ats_checker import check_ats_compatibility
from evidence_classifier import classify_skill_evidence
from resume_section_parser import parse_resume_sections
from project_extractor import extract_projects
from education_extractor import extract_education
from experience_extractor import extract_experience
from experience_calculator import calculate_total_experience
from career_timeline import build_career_timeline
from career_progression import build_career_progression
from career_scoring import calculate_career_intelligence_score
from score_explainer import explain_career_intelligence
from career_recommender import recommend_career_paths
from skill_gap_analyzer import analyze_skill_gaps
from achievement_analyzer import analyze_achievement_quality
from achievement_scorer import score_achievement
from achievement_analytics import analyze_achievement_scores
from achievement_improver import analyze_achievement_for_improvement

def generate_candidate_profile(resume_text, target_role=None):

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    # Step 1: Parse resume sections
    resume_sections = parse_resume_sections(resume_text)
    education = extract_education(resume_sections)
    # Extract structured project information
    projects = extract_projects(resume_sections)
    experience = extract_experience(resume_sections)

    experience_summary = calculate_total_experience(experience)
    career_timeline = build_career_timeline(experience)
    career_progression = build_career_progression(experience)

    # Step 2: Extract technical skills
    skills = extract_skills(resume_text)

    # Step 3: Categorize skills
    categories = categorize_skills(skills)

    # Step 4: Extract supporting evidence
    evidence = extract_skill_evidence(resume_text)
    classified_evidence = classify_skill_evidence(evidence)

    # Step 5: Perform ATS analysis
    ats_result = check_ats_compatibility(resume_text)

    # Step 6: Analyze achievement quality
    achievement_analysis = analyze_achievement_quality(resume_text)

    # Step 7: Score individual achievements
    scored_achievements = [
        {
            "statement": statement,
            **score_achievement(statement)
        }
        for statement in achievement_analysis["analyzed_statements"]
    ]

    # Calculate overall achievement score
    if scored_achievements:
        average_achievement_score = round(
            sum(item["score"] for item in scored_achievements)
            / len(scored_achievements),
            2
        )

        if average_achievement_score >= 80:
            achievement_rating = "Excellent"
        elif average_achievement_score >= 60:
            achievement_rating = "Strong"
        elif average_achievement_score >= 40:
            achievement_rating = "Moderate"
        else:
            achievement_rating = "Needs Improvement"
    else:
        average_achievement_score = None
        achievement_rating = "Not Analyzed"

    achievement_scoring = {
        "average_score": average_achievement_score,
        "rating": achievement_rating,
        "total_scored": len(scored_achievements),
        "individual_scores": scored_achievements
    }

    # Step 8: Analyze achievement performance
    achievement_analytics = analyze_achievement_scores(
        scored_achievements
    )

    # Step 9: Generate individual achievement improvement guidance
    achievement_improvements = [
        analyze_achievement_for_improvement(
            item["statement"]
        )
        for item in scored_achievements
    ]

    # Step 10: Calculate evidence statistics
    total_evidence_items = sum(
        len(lines)
        for lines in evidence.values()
    )

    # Step 11: Generate structured profile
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
        "career_timeline": career_timeline,
        "career_progression": career_progression,
        "achievement_quality": achievement_analysis,
        "achievement_scoring": achievement_scoring,
        "achievement_analytics": achievement_analytics,
        "achievement_improvements": achievement_improvements,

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
    profile["career_intelligence"] = (
        calculate_career_intelligence_score(profile)
    )

    profile["career_explanation"] = (
        explain_career_intelligence(profile)
    )

    profile["career_recommendations"] = (
        recommend_career_paths(profile)
    )

    # Step 12: Analyze career skill gaps when a target role is provided
    if target_role:
        profile["career_skill_gaps"] = analyze_skill_gaps(
            profile,
            target_role
        )

    return profile