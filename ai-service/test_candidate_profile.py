from candidate_profile import generate_candidate_profile


# ============================================================
# BASIC CANDIDATE PROFILE HELPER
# ============================================================

def build_basic_candidate_profile():

    resume_text = """
    Aditya Kumar

    EDUCATION
    B.Tech Computer Science

    SKILLS
    Java, Python, Spring Boot, PostgreSQL, SQL

    PROJECTS
    AI Career Intelligence Platform

    Developed backend applications using Java.
    Built REST APIs using Spring Boot.
    Worked with Python for AI development.
    Managed databases using PostgreSQL and SQL.

    CONTACT
    Email: aditya@example.com
    Phone: 9876543210
    """

    profile = generate_candidate_profile(resume_text)

    print("\n========== CANDIDATE PROFILE ==========")

    print("\nSKILLS:")
    print(profile["skills"])

    print("\nSKILL EVIDENCE:")
    print(profile["skill_evidence"])

    print("\nCLASSIFIED SKILL EVIDENCE:")
    print(profile["classified_skill_evidence"])

    print("\nRESUME QUALITY:")
    print(profile["resume_quality"])

    print("\nSTATISTICS:")
    print(profile["statistics"])

    print("\n=======================================")

    assert profile["profile_status"] == "generated"
    assert profile["statistics"]["total_skills"] > 0
    assert "Java" in profile["skills"]["technical"]
    assert "Spring Boot" in profile["skills"]["technical"]

    return profile


# ============================================================
# BASIC CANDIDATE PROFILE TEST
# ============================================================

def test_basic_candidate_profile():

    profile = build_basic_candidate_profile()

    assert profile["profile_status"] == "generated"
    assert profile["statistics"]["total_skills"] > 0
    assert "Java" in profile["skills"]["technical"]
    assert "Spring Boot" in profile["skills"]["technical"]


# ============================================================
# EVIDENCE CLASSIFICATION INTEGRATION
# ============================================================

def test_evidence_classification_integration():

    profile = build_basic_candidate_profile()

    classified = profile["classified_skill_evidence"]

    assert isinstance(classified, dict)

    for skill, evidence_items in classified.items():

        for item in evidence_items:

            assert "line" in item
            assert "evidence_type" in item
            assert "signal_strength" in item
            assert "explanation" in item

    print("Evidence classification integration passed!")


# ============================================================
# RESUME SECTION INTEGRATION
# ============================================================

def test_resume_section_integration():

    resume_text = """
    Aditya Kumar

    EDUCATION
    B.Tech Computer Science

    SKILLS
    Java, Python, Spring Boot, PostgreSQL, SQL

    PROJECTS
    AI Career Intelligence Platform

    Developed backend applications using Java.
    Built REST APIs using Spring Boot.
    """

    profile = generate_candidate_profile(resume_text)

    sections = profile["resume_sections"]

    assert isinstance(sections, dict)

    assert "education" in sections
    assert "skills" in sections
    assert "projects" in sections

    assert "B.Tech Computer Science" in sections["education"]

    assert any(
        "Java" in line and "Python" in line
        for line in sections["skills"]
    )

    assert any(
        "Developed backend applications" in line
        for line in sections["projects"]
    )

    print("Resume section integration passed!")


# ============================================================
# PROJECT EXTRACTION INTEGRATION
# ============================================================

def test_project_extraction_integration():

    resume_text = """
    Aditya Kumar

    PROJECTS
    AI Career Intelligence Platform

    Developed backend applications using Java.
    Built REST APIs using Spring Boot.
    Worked with Python for AI development.
    Managed databases using PostgreSQL and SQL.
    """

    profile = generate_candidate_profile(resume_text)

    projects = profile["projects"]

    assert isinstance(projects, list)
    assert len(projects) > 0

    first_project = projects[0]

    assert first_project["project_name"] == (
        "AI Career Intelligence Platform"
    )

    assert "Java" in first_project["technologies"]
    assert "Spring Boot" in first_project["technologies"]
    assert "Python" in first_project["technologies"]

    assert len(first_project["description"]) > 0

    print("Project extraction integration passed!")


# ============================================================
# EDUCATION EXTRACTION INTEGRATION
# ============================================================

def test_education_extraction_integration():

    resume_text = """
    Aditya Kumar

    EDUCATION
    B.Tech Computer Science
    """

    profile = generate_candidate_profile(resume_text)

    assert "education" in profile

    assert len(profile["education"]) > 0

    assert profile["education"][0]["degree"] is not None

    assert profile["education"][0]["field_of_study"] == (
        "Computer Science"
    )

    print("Education extraction integration passed!")


# ============================================================
# PROFESSIONAL EXPERIENCE INTEGRATION
# ============================================================

def test_professional_experience_integration():

    experience_resume = """
    Aditya Kumar

    EXPERIENCE

    Software Engineer Intern | Google
    January 2025 - June 2025

    Developed REST APIs using Java.
    Improved API performance by 35%.
    """

    profile = generate_candidate_profile(experience_resume)

    experience = profile["professional_experience"]

    assert len(experience["records"]) == 1

    assert (
        experience["records"][0]["job_title"]
        == "Software Engineer Intern"
    )

    assert experience["records"][0]["company"] == "Google"

    assert experience["summary"]["total_months"] == 6

    assert len(
        experience["records"][0]["achievements"]
    ) > 0

    assert "35%" in (
        experience["records"][0]["achievement_metrics"][0]["metrics"]
    )

    print("Professional experience integration passed!")


# ============================================================
# CAREER TIMELINE INTEGRATION
# ============================================================

def test_career_timeline_integration():

    resume_text = """
    Aditya Kumar

    EXPERIENCE

    Software Engineer Intern | Google
    January 2025 - June 2025

    Developed REST APIs using Java.
    Improved API performance by 35%.
    """

    profile = generate_candidate_profile(resume_text)

    timeline = profile["career_timeline"]

    assert "timeline" in timeline
    assert "employment_gaps" in timeline
    assert "overlaps" in timeline
    assert "summary" in timeline

    assert timeline["summary"]["total_jobs"] == 1

    assert timeline["timeline"][0]["company"] == "Google"

    print("Career timeline integration passed!")


# ============================================================
# CAREER PROGRESSION INTEGRATION
# ============================================================

def test_career_progression_integration():

    resume_text = """
    Aditya Kumar

    EXPERIENCE

    Software Engineer | Company A
    January 2022 - December 2023
    Developed backend applications.

    Senior Software Engineer | Company B
    January 2024 - Present
    Led a team of five developers.
    """

    profile = generate_candidate_profile(resume_text)

    progression = profile["career_progression"]

    assert "progression" in progression
    assert "summary" in progression

    assert progression["summary"]["total_roles"] == 2
    assert progression["summary"]["promotion_signals"] == 1
    assert progression["summary"]["leadership_growth_signals"] == 1

    print("Career progression integration passed!")


# ============================================================
# CAREER INTELLIGENCE SCORING INTEGRATION
# ============================================================

def test_career_scoring_integration():

    resume_text = """
    Aditya Kumar

    EDUCATION
    B.Tech Computer Science

    SKILLS
    Java, Python, Spring Boot, PostgreSQL, SQL

    PROJECTS
    AI Career Intelligence Platform

    Developed backend applications using Java.
    Built REST APIs using Spring Boot.
    Worked with Python for AI development.
    Managed databases using PostgreSQL and SQL.

    CONTACT
    Email: aditya@example.com
    Phone: 9876543210
    """

    profile = generate_candidate_profile(resume_text)

    intelligence = profile["career_intelligence"]

    assert "score" in intelligence
    assert "category" in intelligence
    assert "dimensions" in intelligence
    assert "coverage" in intelligence
    assert "explanation" in intelligence

    assert intelligence["score"] is not None

    assert (
        intelligence["dimensions"]["technical_skills"]["score"]
        is not None
    )

    print("Career intelligence scoring integration passed!")


# ============================================================
# CAREER SCORE EXPLANATION INTEGRATION
# ============================================================

def test_score_explanation_integration():

    resume_text = """
    Aditya Kumar

    EDUCATION
    B.Tech Computer Science

    SKILLS
    Java, Python, Spring Boot, PostgreSQL, SQL

    PROJECTS
    AI Career Intelligence Platform

    Developed backend applications using Java.
    Built REST APIs using Spring Boot.
    Worked with Python for AI development.
    Managed databases using PostgreSQL and SQL.

    CONTACT
    Email: aditya@example.com
    Phone: 9876543210
    """

    profile = generate_candidate_profile(resume_text)

    explanation = profile["career_explanation"]

    assert "overall_score" in explanation
    assert "dimension_explanations" in explanation
    assert "limitations" in explanation

    assert explanation["overall_score"] == (
        profile["career_intelligence"]["score"]
    )

    assert (
        "technical_skills"
        in explanation["dimension_explanations"]
    )

    assert len(explanation["limitations"]) > 0

    print("Score explanation integration passed!")


# ============================================================
# CAREER RECOMMENDATION INTEGRATION
# ============================================================

def test_career_recommendation_integration():

    resume_text = """
    Aditya Kumar

    EDUCATION
    B.Tech Computer Science

    SKILLS
    Java, Python, Spring Boot, PostgreSQL, SQL, Git

    PROJECTS
    AI Career Intelligence Platform

    Developed backend applications using Java.
    Built REST APIs using Spring Boot.
    Worked with Python for AI development.
    Managed databases using PostgreSQL and SQL.

    CONTACT
    Email: aditya@example.com
    Phone: 9876543210
    """

    profile = generate_candidate_profile(resume_text)

    result = profile["career_recommendations"]

    assert "recommendations" in result

    assert len(result["recommendations"]) > 0

    first_recommendation = result["recommendations"][0]

    assert "career_path" in first_recommendation
    assert "alignment_score" in first_recommendation
    assert "missing_skills" in first_recommendation

    print("Career recommendation integration passed!")


# ============================================================
# ACHIEVEMENT QUALITY INTEGRATION
# ============================================================

def test_achievement_quality_integration():

    resume_text = """
    Aditya Kumar

    EXPERIENCE

    Software Engineer Intern | Google
    January 2025 - June 2025

    Developed REST APIs using Java.
    Improved API performance by 35%.
    Generated ₹5 lakh in revenue.
    """

    profile = generate_candidate_profile(resume_text)

    achievement = profile["achievement_quality"]

    assert isinstance(achievement, dict)

    assert "quantified_achievements" in achievement
    assert "strong_achievements" in achievement
    assert "moderate_statements" in achievement
    assert "weak_statements" in achievement
    assert "quality_summary" in achievement
    assert "suggestions" in achievement

    assert achievement["quality_summary"]["quantified_count"] >= 2
    assert achievement["quality_summary"]["strong_count"] >= 2

    print("Achievement quality integration passed!")


# ============================================================
# ACHIEVEMENT SCORING INTEGRATION
# ============================================================

def test_achievement_scoring_integration():

    resume_text = """
    Aditya Kumar

    EXPERIENCE

    Software Engineer Intern | Google
    January 2025 - June 2025

    Developed REST APIs using Java.
    Improved API performance by 35%.
    Generated ₹5 lakh in revenue.
    """

    profile = generate_candidate_profile(resume_text)

    assert "achievement_scoring" in profile

    scoring = profile["achievement_scoring"]

    assert scoring["total_scored"] > 0
    assert isinstance(scoring["individual_scores"], list)

    assert scoring["average_score"] is not None

    assert 0 <= scoring["average_score"] <= 100

    for achievement in scoring["individual_scores"]:

        assert "statement" in achievement
        assert "score" in achievement

        assert 0 <= achievement["score"] <= 100

    print("Achievement scoring integration passed!")


# ============================================================
# ACHIEVEMENT ANALYTICS INTEGRATION
# ============================================================

def test_achievement_analytics_integration():

    resume_text = """
    Aditya Kumar

    EXPERIENCE

    Software Engineer Intern | Google
    January 2025 - June 2025

    Developed REST APIs using Java.
    Improved API performance by 35%.
    Generated ₹5 lakh in revenue.
    """

    profile = generate_candidate_profile(resume_text)

    assert "achievement_analytics" in profile

    analytics = profile["achievement_analytics"]

    assert analytics["total_achievements"] > 0
    assert analytics["average_score"] is not None

    assert 0 <= analytics["average_score"] <= 100

    assert isinstance(analytics["dimension_analysis"], dict)
    assert isinstance(analytics["strongest_dimensions"], list)
    assert isinstance(analytics["improvement_areas"], list)
    assert isinstance(analytics["rating_distribution"], dict)
    assert isinstance(analytics["recommendations"], list)

    assert analytics["overall_insight"]

    print("Achievement analytics integration passed!")


# ============================================================
# ACHIEVEMENT IMPROVEMENT INTEGRATION
# ============================================================

def test_achievement_improvement_integration():

    resume_text = """
    Aditya Kumar

    EXPERIENCE

    Software Engineer Intern | Google
    January 2025 - June 2025

    Developed REST APIs using Java.
    Improved API performance by 35%.
    Generated ₹5 lakh in revenue.
    """

    profile = generate_candidate_profile(resume_text)

    assert "achievement_improvements" in profile

    improvements = profile["achievement_improvements"]

    scoring = profile["achievement_scoring"]

    assert isinstance(improvements, list)

    assert len(improvements) == scoring["total_scored"]

    for item in improvements:

        assert "original_statement" in item
        assert "current_score" in item
        assert "current_rating" in item
        assert "strengths" in item
        assert "improvement_details" in item
        assert "total_improvement_areas" in item
        assert "accuracy_notice" in item

        assert isinstance(item["strengths"], list)
        assert isinstance(item["improvement_details"], list)

    print("Achievement improvement integration passed!")


# ============================================================
# EMPTY RESUME ACHIEVEMENT SCORING
# ============================================================

def test_empty_resume_achievement_scoring():

    try:
        generate_candidate_profile("")

        assert False, "Expected ValueError for empty resume."

    except ValueError as error:

        assert str(error) == "Resume text cannot be empty."

    print("Empty resume validation passed!")


# ============================================================
# RUN ALL TESTS
# ============================================================

if __name__ == "__main__":

    test_basic_candidate_profile()

    test_evidence_classification_integration()

    test_resume_section_integration()

    test_project_extraction_integration()

    test_education_extraction_integration()

    test_professional_experience_integration()

    test_career_timeline_integration()

    test_career_progression_integration()

    test_career_scoring_integration()

    test_score_explanation_integration()

    test_career_recommendation_integration()

    test_achievement_quality_integration()

    test_achievement_scoring_integration()

    test_achievement_analytics_integration()

    test_achievement_improvement_integration()

    test_empty_resume_achievement_scoring()

    print("\nALL CANDIDATE PROFILE TESTS PASSED!")