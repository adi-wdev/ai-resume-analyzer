from learning_content import LEARNING_CONTENT
from skill_gap_analyzer import build_learning_sequence


def generate_learning_roadmap(
    missing_skills,
    candidate_skills=None
):

    if candidate_skills is None:
        candidate_skills = []

    if not missing_skills:
        return {
            "message": "You already have all the required skills!",
            "total_skills_to_learn": 0,
            "total_estimated_hours": 0,
            "learning_roadmap": []
        }

    # Generate prerequisite-aware sequence
    learning_sequence = build_learning_sequence(
        missing_skills,
        candidate_skills
    )

    learning_roadmap = []
    total_estimated_hours = 0

    for item in learning_sequence:

        skill = item["skill"]
        skill_lower = skill.casefold()

        content = LEARNING_CONTENT.get(skill_lower)

        if content is None:
            content = {
                "difficulty": "Beginner",
                "estimated_hours": 15,
                "objectives": [
                    f"Understand {skill} fundamentals",
                    f"Learn important {skill} concepts",
                    f"Apply {skill} in practical development"
                ],
                "project": f"Build a practical project using {skill}",
                "milestones": [
                    f"Understand the fundamentals of {skill}",
                    f"Complete practical exercises using {skill}",
                    f"Build a working project using {skill}"
                ]
            }

        estimated_hours = content["estimated_hours"]

        total_estimated_hours += estimated_hours

        learning_roadmap.append({

            "step": item["step"],

            "skill": skill,

            "reason": item["reason"],

            "prerequisites": item["prerequisites"],

            "difficulty": content["difficulty"],

            "estimated_hours": estimated_hours,

            "learning_objectives": content["objectives"],

            "practical_project": content["project"],

            "completion_milestones": content["milestones"]

        })

    return {

        "message": "Personalized learning roadmap generated successfully",

        "total_skills_to_learn": len(learning_roadmap),

        "total_estimated_hours": total_estimated_hours,

        "learning_roadmap": learning_roadmap

    }