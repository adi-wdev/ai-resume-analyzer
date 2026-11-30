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

EVIDENCE_SCORES = {
    "leadership": 100,
    "professional": 90,
    "practical": 75,
    "academic": 60,
    "developing": 40,
    "low": 20,
    "unclear": 10,
    "negative": 0
}


def get_skill_evidence_scores(profile):

    classified_evidence = profile.get(
        "classified_skill_evidence", {}
    )

    evidence_scores = {}

    for skill, evidence_items in classified_evidence.items():

        scores = [
            EVIDENCE_SCORES.get(
                item.get("signal_strength", "unclear"),
                10
            )
            for item in evidence_items
        ]

        if scores:
            evidence_scores[skill.casefold()] = max(scores)

    return evidence_scores


def recommend_career_paths(profile, top_n=3):

    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 1:
        raise ValueError("top_n must be a positive integer.")

    candidate_skills = {
        skill.casefold(): skill
        for skill in profile.get(
            "skills", {}
        ).get("technical", [])
    }

    if not candidate_skills:
        return {
            "recommendations": [],
            "message": "No technical skills were identified.",
            "total_paths_analyzed": len(ROLE_PROFILES)
        }

    evidence_scores = get_skill_evidence_scores(profile)

    recommendations = []

    for role, details in ROLE_PROFILES.items():

        required_skills = details["required_skills"]

        matched_skills = [
            skill for skill in required_skills
            if skill.casefold() in candidate_skills
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill.casefold() not in candidate_skills
        ]

        skill_coverage = (
            len(matched_skills) / len(required_skills)
        ) * 100

        total_evidence = sum(
            evidence_scores.get(skill.casefold(), 0)
            for skill in required_skills
        )

        evidence_score = total_evidence / len(required_skills)

        alignment_score = round(
            (skill_coverage * 0.7) +
            (evidence_score * 0.3),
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

        evidence_supported_skills = [
            skill for skill in matched_skills
            if evidence_scores.get(skill.casefold(), 0) >= 60
        ]

        recommendations.append({

            "career_path": role,

            "description": details["description"],

            "alignment_score": alignment_score,

            "skill_coverage_score": round(
                skill_coverage, 2
            ),

            "evidence_score": round(
                evidence_score, 2
            ),

            "category": category,

            "matched_skills": matched_skills,

            "missing_skills": missing_skills,

            "evidence_supported_skills": evidence_supported_skills,

            "explanation": (
                f"{len(matched_skills)} of "
                f"{len(required_skills)} required skills "
                f"were identified. "
                f"{len(evidence_supported_skills)} matched skills "
                f"have academic or stronger supporting evidence."
            )
        })

    recommendations.sort(
        key=lambda item: (
            item["alignment_score"],
            item["skill_coverage_score"]
        ),
        reverse=True
    )

    return {

        "recommendations": recommendations[:top_n],

        "message": "Career paths ranked using skill coverage and evidence strength.",

        "total_paths_analyzed": len(ROLE_PROFILES),

        "scoring_method": {
            "skill_coverage_weight": 70,
            "evidence_strength_weight": 30
        },

        "assessment_limitation": (
            "Recommendations are heuristic estimates based on "
            "resume-extracted skills and evidence. They do not "
            "establish actual proficiency, job readiness, or "
            "hiring probability."
        )
    }