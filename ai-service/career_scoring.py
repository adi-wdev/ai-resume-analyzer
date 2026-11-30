def clamp_score(score):
    return round(max(0, min(100, score)), 2)


def calculate_skill_evidence_score(profile):

    evidence = profile.get("classified_skill_evidence", {})

    if not evidence:
        return None

    signal_scores = {
        "leadership": 100,
        "professional": 90,
        "practical": 75,
        "academic": 60,
        "developing": 40,
        "low": 20,
        "unclear": 10,
        "negative": 0
    }

    skill_scores = []

    for skill, items in evidence.items():

        scores = []

        for item in items:

            strength = item.get("signal_strength", "unclear")

            scores.append(
                signal_scores.get(strength, 10)
            )

        if scores:
            skill_scores.append(max(scores))

    if not skill_scores:
        return None

    return clamp_score(
        sum(skill_scores) / len(skill_scores)
    )


def calculate_experience_score(profile):

    experience = profile.get(
        "professional_experience", {}
    )

    records = experience.get("records", [])

    if not records:
        return None

    record_scores = []

    for record in records:

        score = 0

        if record.get("job_title"):
            score += 20

        if record.get("company"):
            score += 20

        if record.get("start_date"):
            score += 20

        if record.get("responsibilities"):
            score += 20

        if record.get("achievements"):
            score += 20

        record_scores.append(score)

    return clamp_score(
        sum(record_scores) / len(record_scores)
    )


def calculate_project_score(profile):

    projects = profile.get("projects", [])

    if not projects:
        return None

    project_scores = []

    for project in projects:

        score = 0

        if project.get("project_name"):
            score += 25

        if project.get("description"):
            score += 25

        if project.get("technologies"):
            score += 50

        project_scores.append(score)

    return clamp_score(
        sum(project_scores) / len(project_scores)
    )


def calculate_achievement_score(profile):

    experience = profile.get(
        "professional_experience", {}
    )

    records = experience.get("records", [])

    achievements = []

    for record in records:
        achievements.extend(
            record.get("achievements", [])
        )

    if not achievements:
        return None

    quantified = 0

    for record in records:
        for achievement in record.get(
            "achievement_metrics", []
        ):
            if achievement.get("metrics"):
                quantified += 1

    achievement_count = len(achievements)

    score = min(achievement_count / 5, 1) * 60

    quantified_score = (
        min(quantified / achievement_count, 1) * 40
    )

    return clamp_score(score + quantified_score)


def calculate_education_score(profile):

    education = profile.get("education", [])

    if not education:
        return None

    scores = []

    for record in education:

        score = 0

        if record.get("degree"):
            score += 40

        if record.get("field_of_study"):
            score += 30

        if record.get("institution"):
            score += 20

        if record.get("graduation_year"):
            score += 10

        scores.append(score)

    return clamp_score(
        sum(scores) / len(scores)
    )


def calculate_progression_score(profile):

    progression_data = profile.get(
        "career_progression", {}
    )

    summary = progression_data.get("summary", {})

    total_roles = summary.get("total_roles", 0)

    if total_roles < 2:
        return None

    transitions = summary.get(
        "total_transitions_analyzed", 0
    )

    if transitions == 0:
        return None

    promotion_signals = summary.get(
        "promotion_signals", 0
    )

    leadership_signals = summary.get(
        "leadership_growth_signals", 0
    )

    score = 40

    score += min(promotion_signals * 20, 40)

    score += min(leadership_signals * 20, 20)

    return clamp_score(score)


def calculate_career_intelligence_score(profile):

    dimensions = {
        "technical_skills": {
            "weight": 30,
            "score": calculate_skill_evidence_score(profile)
        },
        "professional_experience": {
            "weight": 25,
            "score": calculate_experience_score(profile)
        },
        "projects": {
            "weight": 20,
            "score": calculate_project_score(profile)
        },
        "achievements": {
            "weight": 10,
            "score": calculate_achievement_score(profile)
        },
        "education": {
            "weight": 10,
            "score": calculate_education_score(profile)
        },
        "career_progression": {
            "weight": 5,
            "score": calculate_progression_score(profile)
        }
    }

    available_dimensions = {
        name: data
        for name, data in dimensions.items()
        if data["score"] is not None
    }

    if not available_dimensions:

        return {
            "score": None,
            "category": "Insufficient information",
            "dimensions": dimensions,
            "coverage": 0,
            "explanation": (
                "Not enough structured information "
                "to assess this candidate profile."
            )
        }

    total_weight = sum(
        data["weight"]
        for data in available_dimensions.values()
    )

    weighted_score = sum(
        data["score"] * data["weight"]
        for data in available_dimensions.values()
    )

    final_score = clamp_score(
        weighted_score / total_weight
    )

    if final_score >= 80:
        category = "Strong profile evidence"
    elif final_score >= 60:
        category = "Good profile evidence"
    elif final_score >= 40:
        category = "Developing profile evidence"
    else:
        category = "Limited profile evidence"

    coverage = round(
        total_weight / 100 * 100, 2
    )

    return {
        "score": final_score,
        "category": category,
        "dimensions": dimensions,
        "coverage": coverage,
        "explanation": (
            "This score measures the completeness and "
            "strength of evidence extracted from the resume. "
            "It does not predict hiring probability or "
            "measure a candidate's true ability."
        )
    }