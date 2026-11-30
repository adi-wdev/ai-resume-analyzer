from candidate_profile import generate_candidate_profile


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


# Basic profile tests
assert profile["profile_status"] == "generated"
assert profile["statistics"]["total_skills"] > 0
assert "Java" in profile["skills"]["technical"]
assert "Spring Boot" in profile["skills"]["technical"]


# Evidence classification integration tests
classified = profile["classified_skill_evidence"]

assert isinstance(classified, dict)

for skill, evidence_items in classified.items():
    for item in evidence_items:
        assert "line" in item
        assert "evidence_type" in item
        assert "signal_strength" in item
        assert "explanation" in item

# Resume section integration tests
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

print("\nEvidence classification integration passed!")


# Project extraction integration tests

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

# Education extraction tests
assert "education" in profile

assert len(profile["education"]) > 0

assert profile["education"][0]["degree"] is not None

assert profile["education"][0]["field_of_study"] == "Computer Science"

print("Project extraction integration passed!")
print("Candidate profile test passed!")

# Professional experience integration test

experience_resume = """
Aditya Kumar

EXPERIENCE

Software Engineer Intern | Google
January 2025 - June 2025
Developed REST APIs using Java.
Improved API performance by 35%.
"""

experience_profile = generate_candidate_profile(experience_resume)

experience = experience_profile["professional_experience"]

assert len(experience["records"]) == 1

assert experience["records"][0]["job_title"] == "Software Engineer Intern"

assert experience["records"][0]["company"] == "Google"

assert experience["summary"]["total_months"] == 6

assert len(experience["records"][0]["achievements"]) > 0

assert "35%" in experience["records"][0]["achievement_metrics"][0]["metrics"]

print("Professional experience integration passed!")

# Career timeline integration test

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


test_career_timeline_integration()

print("Career timeline integration passed!")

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


test_career_progression_integration()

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

    assert intelligence["dimensions"]["technical_skills"]["score"] is not None

    print("Career intelligence scoring integration passed!")

    test_career_scoring_integration()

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

        assert "technical_skills" in explanation["dimension_explanations"]

        assert len(explanation["limitations"]) > 0

        print("Score explanation integration passed!")
        test_score_explanation_integration()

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

            assert "career_path" in result["recommendations"][0]
            assert "alignment_score" in result["recommendations"][0]
            assert "missing_skills" in result["recommendations"][0]

            print("Career recommendation integration passed!")


        test_career_recommendation_integration()

# Achievement Quality Intelligence integration test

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


test_achievement_quality_integration()
