ROLE_PROFILES = {
    "Backend Developer": {
        "required_skills": [
            "Java", "Python", "SQL",
            "Spring Boot", "PostgreSQL",
            "Git", "Docker"
        ],
        "description": "Develops server-side applications, APIs and backend systems."
    },

    "Frontend Developer": {
        "required_skills": [
            "HTML", "CSS", "JavaScript",
            "React", "Git"
        ],
        "description": "Builds user interfaces and interactive web applications."
    },

    "Full Stack Developer": {
        "required_skills": [
            "HTML", "CSS", "JavaScript",
            "React", "Node.js", "SQL",
            "Git"
        ],
        "description": "Develops both frontend and backend components of applications."
    },

    "Data Analyst": {
        "required_skills": [
            "Python", "SQL",
            "PostgreSQL", "MySQL"
        ],
        "description": "Analyzes data and produces actionable insights."
    },

    "Machine Learning Engineer": {
        "required_skills": [
            "Python", "SQL",
            "TensorFlow", "PyTorch"
        ],
        "description": "Develops and deploys machine learning systems."
    },

    "Cloud and DevOps Engineer": {
        "required_skills": [
            "Linux", "Docker", "AWS",
            "Git", "Python"
        ],
        "description": "Builds and maintains cloud infrastructure and deployment pipelines."
    }
}


def recommend_career_paths(profile, top_n=3):

    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 1:
        raise ValueError("top_n must be a positive integer.")

    candidate_skills = set(
        profile.get("skills", {}).get("technical", [])
    )

    if not candidate_skills:
        return {
            "recommendations": [],
            "message": "No technical skills were identified in the candidate profile.",
            "total_paths_analyzed": len(ROLE_PROFILES)
        }

    recommendations = []

    for role, details in ROLE_PROFILES.items():

        required_skills = details["required_skills"]

        matched_skills = [
            skill for skill in required_skills
            if skill in candidate_skills
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in candidate_skills
        ]

        alignment_score = round(
            len(matched_skills) / len(required_skills) * 100,
            2
        )

        if alignment_score >= 75:
            category = "High skill alignment"
        elif alignment_score >= 50:
            category = "Moderate skill alignment"
        elif alignment_score > 0:
            category = "Early skill alignment"
        else:
            category = "No identified skill alignment"

        recommendations.append({
            "career_path": role,
            "description": details["description"],
            "alignment_score": alignment_score,
            "category": category,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "explanation": (
                f"{len(matched_skills)} of "
                f"{len(required_skills)} listed skills "
                f"were identified in the resume."
            )
        })

    recommendations.sort(
        key=lambda item: (
            item["alignment_score"],
            len(item["matched_skills"])
        ),
        reverse=True
    )

    return {
        "recommendations": recommendations[:top_n],
        "message": "Career paths ranked by skill alignment.",
        "total_paths_analyzed": len(ROLE_PROFILES),
        "assessment_limitation": (
            "Skill alignment is based on resume keyword extraction. "
            "It does not establish proficiency, job readiness, "
            "or hiring probability."
        )
    }