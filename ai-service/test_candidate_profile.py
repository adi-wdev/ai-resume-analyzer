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