from candidate_profile import generate_candidate_profile

resume = """
EDUCATION
B.Tech Computer Science

SKILLS
Java, Python, SQL, Spring Boot, PostgreSQL, Git

PROJECTS
Developed backend applications using Java and Spring Boot.
"""

profile = generate_candidate_profile(
    resume,
    target_role="Backend Developer"
)

print("\nCareer Skill Gap Analysis:")
print(profile["career_skill_gaps"])