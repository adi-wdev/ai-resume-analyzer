"""
Achievement Improvement Prioritizer

Converts achievement intelligence findings into an ordered
improvement plan.

Prioritizes:
1. Missing or unclear achievement information
2. Unsupported evidence claims
3. Weakly supported claims
4. Achievement quality improvement areas

This module does not verify candidate claims.
"""


DIMENSION_PRIORITY = {
    "personal_ownership": "HIGH",
    "technical_depth": "HIGH",
    "problem_clarity": "MEDIUM",
    "contribution_specificity": "HIGH",
    "scope": "MEDIUM",
    "impact": "HIGH",
    "evidence_completeness": "HIGH"
}


DIMENSION_RECOMMENDATIONS = {
    "personal_ownership": (
        "Clarify your personal contribution and what you were directly "
        "responsible for."
    ),
    "technical_depth": (
        "Explain the technologies, tools and technical approaches you "
        "actually used, including how you applied them."
    ),
    "problem_clarity": (
        "Describe the specific problem or challenge your work addressed."
    ),
    "contribution_specificity": (
        "Explain the specific implementation work you personally completed."
    ),
    "scope": (
        "Quantify the scale of your work using relevant figures such as "
        "users, APIs, transactions, projects or team members."
    ),
    "impact": (
        "Clarify the outcome of your work and provide measurable results "
        "where available."
    ),
    "evidence_completeness": (
        "Identify how the achievement was measured and what supporting "
        "records or evidence are available."
    )
}


PRIORITY_ORDER = {
    "HIGH": 1,
    "MEDIUM": 2,
    "LOW": 3
}


def _add_recommendation(
    recommendations,
    category,
    priority,
    title,
    description,
    source
):
    recommendations.append({
        "category": category,
        "priority": priority,
        "title": title,
        "description": description,
        "source": source
    })


def prioritize_achievement_improvements(report):
    """
    Generate an ordered improvement plan from an achievement
    intelligence report.

    Args:
        report (dict): Output of run_achievement_intelligence().

    Returns:
        dict: Ordered recommendations and prioritization summary.
    """

    if not isinstance(report, dict):
        raise ValueError("report must be a dictionary.")

    recommendations = []

    # --------------------------------------------------
    # 1. Completeness-based priorities
    # --------------------------------------------------

    completeness = report.get("completeness_assessment")

    if isinstance(completeness, dict):

        dimensions = completeness.get("dimensions", {})

        for dimension, details in dimensions.items():

            if not isinstance(details, dict):
                continue

            status = details.get("status")

            if status not in ("MISSING", "NEEDS_CLARIFICATION"):
                continue

            priority = DIMENSION_PRIORITY.get(
                dimension,
                "MEDIUM"
            )

            recommendation = DIMENSION_RECOMMENDATIONS.get(
                dimension,
                "Provide additional information about this achievement."
            )

            if status == "MISSING":
                title = f"Provide missing information: {dimension}"
                priority = "HIGH"
            else:
                title = f"Clarify achievement information: {dimension}"

            _add_recommendation(
                recommendations,
                category="completeness",
                priority=priority,
                title=title,
                description=recommendation,
                source=f"completeness_assessment.{dimension}"
            )

    # --------------------------------------------------
    # 2. Evidence-based priorities
    # --------------------------------------------------

    evidence = report.get("evidence_analysis")

    if isinstance(evidence, dict):

        claims = evidence.get("claim_assessments", [])

        for claim in claims:

            if not isinstance(claim, dict):
                continue

            status = claim.get("support_status")
            category = claim.get("claim_category", "unknown")

            if status == "Unsupported":

                priority = "HIGH"
                description = (
                    "Provide more relevant supporting information for "
                    "this claim. Do not treat the claim as verified."
                )

            elif status == "Weak Relevance":

                priority = "MEDIUM"
                description = (
                    "Strengthen the connection between the supplied "
                    "evidence and this claim."
                )

            elif status == "Potentially Relevant":

                priority = "LOW"
                description = (
                    "Review whether the supplied evidence adequately "
                    "supports this claim."
                )

            else:
                continue

            _add_recommendation(
                recommendations,
                category="evidence",
                priority=priority,
                title=f"Review evidence for {category} claim",
                description=description,
                source=f"evidence_analysis.{category}"
            )

    # --------------------------------------------------
    # 3. Achievement quality priorities
    # --------------------------------------------------

    analytics = report.get("achievement_analytics")

    if isinstance(analytics, dict):

        improvement_areas = analytics.get(
            "improvement_areas",
            []
        )

        for dimension in improvement_areas:

            if not isinstance(dimension, str):
                continue

            _add_recommendation(
                recommendations,
                category="quality",
                priority="MEDIUM",
                title=f"Improve achievement {dimension.replace('_', ' ')}",
                description=(
                    f"Strengthen the {dimension.replace('_', ' ')} "
                    "of your achievement with clearer and more specific "
                    "information."
                ),
                source=f"achievement_analytics.{dimension}"
            )

    # --------------------------------------------------
    # 4. Sort recommendations
    # --------------------------------------------------

    recommendations.sort(
        key=lambda item: PRIORITY_ORDER[item["priority"]]
    )

    # --------------------------------------------------
    # 5. Generate summary
    # --------------------------------------------------

    priority_counts = {
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for recommendation in recommendations:
        priority_counts[recommendation["priority"]] += 1

    if not recommendations:
        overall_status = "NO_IMPROVEMENTS_IDENTIFIED"
    elif priority_counts["HIGH"] > 0:
        overall_status = "HIGH_PRIORITY_IMPROVEMENTS_REQUIRED"
    elif priority_counts["MEDIUM"] > 0:
        overall_status = "MODERATE_IMPROVEMENTS_REQUIRED"
    else:
        overall_status = "MINOR_REVIEW_RECOMMENDED"

    return {
        "prioritization_version": "1.0",
        "overall_status": overall_status,
        "total_recommendations": len(recommendations),
        "priority_summary": priority_counts,
        "recommendations": recommendations,
        "human_review_required": True,
        "independently_verified": False,
        "accuracy_notice": (
            "Priorities are generated from automated analysis of "
            "candidate-provided information. They are recommendations, "
            "not factual verification or guarantees of resume quality."
        )
    }