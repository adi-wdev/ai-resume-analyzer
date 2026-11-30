from career_recommender import ROLE_PROFILES


SKILL_PRIORITIES = {
    "Java": 10,
    "Python": 10,
    "SQL": 9,
    "Spring Boot": 9,
    "JavaScript": 9,
    "React": 8,
    "PostgreSQL": 8,
    "MySQL": 8,
    "Docker": 8,
    "AWS": 8,
    "HTML": 7,
    "CSS": 7,
    "Node.js": 8,
    "Git": 7,
    "TensorFlow": 8,
    "PyTorch": 8,
    "Linux": 8
}


SKILL_PREREQUISITES = {
    "Spring Boot": ["Java"],
    "React": ["JavaScript", "HTML", "CSS"],
    "Node.js": ["JavaScript"],
    "Docker": ["Linux"],
    "TensorFlow": ["Python"],
    "PyTorch": ["Python"]
}

def build_learning_sequence(missing_skills, candidate_skills):

    candidate_lookup = {
        skill.casefold() for skill in candidate_skills
    }

    sequence = []
    visited = set()
    visiting = set()

    def visit(skill, is_target_skill=False):

        key = skill.casefold()

        if key in candidate_lookup:
            return

        if key in visiting:
            raise ValueError(
                f"Circular skill dependency detected: {skill}"
            )

        if key in visited:
            return

        visiting.add(key)

        prerequisites = SKILL_PREREQUISITES.get(
            skill, []
        )

        for prerequisite in prerequisites:
            visit(prerequisite)

        visiting.remove(key)
        visited.add(key)

        sequence.append({
            "step": len(sequence) + 1,
            "skill": skill,
            "reason": (
                "Target career requirement"
                if is_target_skill
                else "Prerequisite for another skill"
            ),
            "prerequisites": [
                prerequisite
                for prerequisite in prerequisites
                if prerequisite.casefold() not in candidate_lookup
            ]
        })

    for skill in missing_skills:
        visit(skill, is_target_skill=True)

    return sequence

def analyze_skill_gaps(profile, target_role):

    if target_role not in ROLE_PROFILES:
        raise ValueError(
            f"Unknown career path: {target_role}"
        )

    candidate_skills = {
        skill.casefold()
        for skill in profile.get(
            "skills", {}
        ).get("technical", [])
    }

    required_skills = ROLE_PROFILES[target_role][
        "required_skills"
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.casefold() not in candidate_skills
    ]

    skill_gaps = []

    for skill in missing_skills:

        priority = SKILL_PRIORITIES.get(skill, 5)

        prerequisites = SKILL_PREREQUISITES.get(
            skill, []
        )

        missing_prerequisites = [
            prerequisite
            for prerequisite in prerequisites
            if prerequisite.casefold() not in candidate_skills
        ]

        if missing_prerequisites:
            learning_status = "Prerequisites required"
        else:
            learning_status = "Ready to learn"

        skill_gaps.append({

            "skill": skill,

            "priority": priority,

            "priority_category": (
                "Critical" if priority >= 9
                else "High" if priority >= 8
                else "Medium"
            ),

            "prerequisites": prerequisites,

            "missing_prerequisites": missing_prerequisites,

            "learning_status": learning_status

        })

    skill_gaps.sort(
        key=lambda item: (
            bool(item["missing_prerequisites"]),
            -item["priority"]
        )
    )

    learning_sequence = build_learning_sequence(
        missing_skills,
        profile.get("skills", {}).get("technical", [])
    )

    return {

        "target_role": target_role,

        "total_required_skills": len(required_skills),

        "total_available_skills": (
            len(required_skills) - len(missing_skills)
        ),

        "total_skill_gaps": len(skill_gaps),

        "skill_gaps": skill_gaps,

        "learning_recommendation": (
            "Start with prerequisite skills before learning "
            "the advanced skills that depend on them."
            if any(
                gap["missing_prerequisites"]
                for gap in skill_gaps
            )
            else "Start with the highest-priority missing skills."
        ),

        "learning_sequence": learning_sequence

    }