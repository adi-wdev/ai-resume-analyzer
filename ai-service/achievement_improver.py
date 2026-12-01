from achievement_scorer import score_achievement


DIMENSION_GUIDANCE = {
    "action_strength": {
        "title": "Action Strength",
        "guidance": (
            "Start with a clear action verb that describes "
            "what you personally accomplished."
        ),
        "question": (
            "What exactly did you develop, implement, improve or manage?"
        )
    },

    "measurable_impact": {
        "title": "Measurable Impact",
        "guidance": (
            "Include a measurable result that demonstrates "
            "the outcome of your work."
        ),
        "question": (
            "Did your work improve performance, save time, "
            "reduce costs or increase efficiency? By how much?"
        )
    },

    "specificity": {
        "title": "Specificity",
        "guidance": (
            "Mention the specific technologies, systems, "
            "tools or processes involved."
        ),
        "question": (
            "Which technologies, frameworks, databases or "
            "systems did you actually use?"
        )
    },

    "scope": {
        "title": "Scope",
        "guidance": (
            "Explain the scale of your contribution using "
            "real quantities where available."
        ),
        "question": (
            "How many users, applications, APIs, transactions "
            "or team members were involved?"
        )
    },

    "business_impact": {
        "title": "Business Impact",
        "guidance": (
            "Explain why the achievement mattered and "
            "what broader outcome it supported."
        ),
        "question": (
            "How did your work benefit users, customers, "
            "the organization or the overall process?"
        )
    },

    "evidence_quality": {
        "title": "Evidence Quality",
        "guidance": (
            "Explain how the result was measured or evaluated."
        ),
        "question": (
            "Do you have benchmark results, analytics, "
            "testing results or other supporting evidence?"
        )
    }
}


def analyze_achievement_for_improvement(statement):

    if not isinstance(statement, str) or not statement.strip():
        raise ValueError("Achievement statement cannot be empty.")

    scoring = score_achievement(statement)

    dimensions = scoring["dimensions"]

    improvement_details = []

    for dimension, score in dimensions.items():

        if score >= 70:
            continue

        guidance = DIMENSION_GUIDANCE.get(dimension)

        if not guidance:
            continue

        improvement_details.append({
            "dimension": dimension,
            "title": guidance["title"],
            "current_score": score,
            "guidance": guidance["guidance"],
            "question": guidance["question"]
        })

    return {
        "original_statement": statement.strip(),
        "current_score": scoring["score"],
        "current_rating": scoring["rating"],
        "dimension_scores": dimensions,
        "strengths": [
            dimension
            for dimension, score in dimensions.items()
            if score >= 70
        ],
        "improvement_details": improvement_details,
        "total_improvement_areas": len(improvement_details),
        "rewrite_status": "Not Generated",
        "accuracy_notice": (
            "No achievements, metrics, technologies or outcomes "
            "have been invented. Additional candidate information "
            "is required before generating an improved statement."
        )
    }