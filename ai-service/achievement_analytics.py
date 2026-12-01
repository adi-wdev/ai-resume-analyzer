from achievement_scorer import SCORING_WEIGHTS


DIMENSION_RECOMMENDATIONS = {
    "action_strength": (
        "Use stronger action verbs such as developed, implemented, "
        "optimized, engineered or automated."
    ),

    "measurable_impact": (
        "Include measurable results such as percentage improvements, "
        "time saved, revenue generated or costs reduced."
    ),

    "specificity": (
        "Describe the specific technology, system, application or "
        "process involved in your achievement."
    ),

    "scope": (
        "Explain the scale of your work using numbers such as users, "
        "customers, projects, transactions or team members."
    ),

    "business_impact": (
        "Explain how your work contributed to productivity, revenue, "
        "customer satisfaction, cost savings or operational efficiency."
    ),

    "evidence_quality": (
        "Provide a credible measurement context, such as benchmark "
        "results, analytics or performance testing."
    )
}


def analyze_achievement_scores(scored_achievements):

    if not scored_achievements:
        return {
            "total_achievements": 0,
            "average_score": None,
            "dimension_analysis": {},
            "strongest_dimensions": [],
            "improvement_areas": [],
            "rating_distribution": {},
            "recommendations": [],
            "overall_insight": (
                "No achievement statements were available for analysis."
            )
        }

    valid_achievements = [
        item for item in scored_achievements
        if isinstance(item, dict)
        and isinstance(item.get("score"), (int, float))
        and isinstance(item.get("dimensions"), dict)
    ]

    if not valid_achievements:
        return {
            "total_achievements": 0,
            "average_score": None,
            "dimension_analysis": {},
            "strongest_dimensions": [],
            "improvement_areas": [],
            "rating_distribution": {},
            "recommendations": [],
            "overall_insight": (
                "No valid achievement scores were available for analysis."
            )
        }

    # 1. Calculate average achievement score.

    average_score = round(
        sum(item["score"] for item in valid_achievements)
        / len(valid_achievements),
        2
    )

    # 2. Calculate rating distribution.

    rating_distribution = {}

    for item in valid_achievements:

        rating = item.get("rating", "Unknown")

        rating_distribution[rating] = (
            rating_distribution.get(rating, 0) + 1
        )

    # 3. Calculate average score for each dimension.

    dimension_analysis = {}

    for dimension in SCORING_WEIGHTS:

        values = [
            item["dimensions"].get(dimension)
            for item in valid_achievements
            if isinstance(
                item["dimensions"].get(dimension),
                (int, float)
            )
        ]

        if not values:
            continue

        dimension_average = round(
            sum(values) / len(values),
            2
        )

        dimension_analysis[dimension] = {
            "average_score": dimension_average,
            "weight": SCORING_WEIGHTS[dimension]
        }

    # 4. Identify strongest dimensions.

    strongest_dimensions = [
        dimension
        for dimension, details in dimension_analysis.items()
        if details["average_score"] >= 70
    ]

    # 5. Identify improvement areas.

    improvement_areas = [
        dimension
        for dimension, details in dimension_analysis.items()
        if details["average_score"] < 50
    ]

    # 6. Generate targeted recommendations.

    recommendations = []

    for dimension in improvement_areas:

        recommendation = DIMENSION_RECOMMENDATIONS.get(dimension)

        if recommendation:
            recommendations.append({
                "dimension": dimension,
                "recommendation": recommendation
            })

    # 7. Generate overall insight.

    if average_score >= 80:

        overall_insight = (
            "The achievements demonstrate strong overall quality. "
            "Focus on maintaining measurable impact and credible evidence."
        )

    elif average_score >= 60:

        overall_insight = (
            "The achievements demonstrate good potential. "
            "Adding stronger evidence, measurable outcomes and scope "
            "could improve their overall quality."
        )

    elif average_score >= 40:

        overall_insight = (
            "The achievements contain useful information, but several "
            "areas need improvement. Focus on measurable outcomes, "
            "specificity and stronger descriptions of your contributions."
        )

    else:

        overall_insight = (
            "The achievement statements need substantial improvement. "
            "Focus on describing concrete actions, specific contributions "
            "and measurable results."
        )

    return {
        "total_achievements": len(valid_achievements),
        "average_score": average_score,
        "dimension_analysis": dimension_analysis,
        "strongest_dimensions": strongest_dimensions,
        "improvement_areas": improvement_areas,
        "rating_distribution": rating_distribution,
        "recommendations": recommendations,
        "overall_insight": overall_insight
    }