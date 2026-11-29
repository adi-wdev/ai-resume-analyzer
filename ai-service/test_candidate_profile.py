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

print("\nRESUME QUALITY:")
print(profile["resume_quality"])

print("\nSTATISTICS:")
print(profile["statistics"])

print("\n=======================================")


assert profile["profile_status"] == "generated"
assert profile["statistics"]["total_skills"] > 0
assert "Java" in profile["skills"]["technical"]
assert "Spring Boot" in profile["skills"]["technical"]

print("\nCandidate profile test passed!")