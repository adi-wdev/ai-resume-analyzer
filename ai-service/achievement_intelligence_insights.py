"""
Achievement Intelligence Insights Engine

Identifies recurring patterns across candidate achievements.

Analyzes:
1. Repeated achievement strengths
2. Recurring quality weaknesses
3. Missing measurable impact
4. Achievement score distribution
5. Completeness assessment patterns
6. Evidence support patterns

This engine does not independently verify candidate claims.
"""


DIMENSION_LABELS = {
    "action_strength": "Action Strength",
    "measurable_impact": "Measurable Impact",
    "specificity": "Specificity",
    "scope": "Scope",
    "business_impact": "Business Impact",
    "evidence_quality": "Evidence Quality"
}


def _get_dimension_averages(scored_achievements):
    """Calculate average scores for achievement dimensions."""

    totals = {}
    counts = {}

    for achievement in scored_achievements:

        if not isinstance(achievement, dict):
            continue

        dimensions = achievement.get("dimensions", {})

        if not isinstance(dimensions, dict):
            continue

        for dimension, score in dimensions.items():

            if not isinstance(score, (int, float)):
                continue

            totals[dimension] = totals.get(dimension, 0) + score
            counts[dimension] = counts.get(dimension, 0) + 1

    return {
        dimension: round(totals[dimension] / counts[dimension], 2)
        for dimension in totals
    }


def generate_achievement_intelligence_insights(report):
    """
    Generate cross-achievement insights from an intelligence report.

    Args:
        report (dict): Output of run_achievement_intelligence().

    Returns:
        dict: Achievement intelligence insights.
    """

    if not isinstance(report, dict):
        raise ValueError("report must be a dictionary.")

    scored_achievements = report.get("scored_achievements", [])

    if not isinstance(scored_achievements, list):
        raise ValueError("scored_achievements must be a list.")

    insights = []

    # --------------------------------------------------
    # 1. Achievement score patterns
    # --------------------------------------------------

    valid_scores = [
        achievement["score"]
        for achievement in scored_achievements
        if isinstance(achievement, dict)
        and isinstance(achievement.get("score"), (int, float))
    ]

    if valid_scores:

        average_score = round(
            sum(valid_scores) / len(valid_scores),
            2
        )

        if average_score >= 75:
            insights.append({
                "category": "overall_quality",
                "type": "strength",
                "title": "Strong overall achievement quality",
                "description": (
                    "Your achievements demonstrate consistently "
                    "strong overall writing quality."
                )
            })

        elif average_score < 40:
            insights.append({
                "category": "overall_quality",
                "type": "weakness",
                "title": "Achievement quality needs improvement",
                "description": (
                    "Your achievements would benefit from clearer "
                    "contributions, stronger specificity and "
                    "more measurable outcomes."
                )
            })

        else:
            insights.append({
                "category": "overall_quality",
                "type": "observation",
                "title": "Opportunity to strengthen achievements",
                "description": (
                    "Your achievements have a reasonable foundation, "
                    "but further improvements could make them more "
                    "specific and impactful."
                )
            })

    # --------------------------------------------------
    # 2. Repeated strengths and weaknesses
    # --------------------------------------------------

    dimension_averages = _get_dimension_averages(
        scored_achievements
    )

    strengths = [
        dimension
        for dimension, average in dimension_averages.items()
        if average >= 75
    ]

    weaknesses = [
        dimension
        for dimension, average in dimension_averages.items()
        if average < 50
    ]

    for dimension in strengths:

        insights.append({
            "category": "recurring_strength",
            "type": "strength",
            "title": (
                f"Consistent strength in "
                f"{DIMENSION_LABELS.get(dimension, dimension)}"
            ),
            "description": (
                f"Your achievements show strong performance in "
                f"{DIMENSION_LABELS.get(dimension, dimension).lower()}."
            )
        })

    for dimension in weaknesses:

        insights.append({
            "category": "recurring_weakness",
            "type": "weakness",
            "title": (
                f"Recurring weakness in "
                f"{DIMENSION_LABELS.get(dimension, dimension)}"
            ),
            "description": (
                f"Your achievements repeatedly need improvement "
                f"in {DIMENSION_LABELS.get(dimension, dimension).lower()}."
            )
        })

    # --------------------------------------------------
    # 3. Missing measurable outcomes
    # --------------------------------------------------

    missing_impact_count = sum(
        1
        for achievement in scored_achievements
        if isinstance(achievement, dict)
        and isinstance(achievement.get("dimensions"), dict)
        and achievement["dimensions"].get("measurable_impact") == 0
    )

    if missing_impact_count > 0:

        insights.append({
            "category": "measurable_impact",
            "type": "improvement_pattern",
            "title": "Achievements frequently lack measurable impact",
            "description": (
                f"{missing_impact_count} achievement(s) have no "
                "measurable-impact score. Consider adding genuine "
                "metrics or clearly describing qualitative outcomes."
            )
        })

    # --------------------------------------------------
    # 4. Completeness patterns
    # --------------------------------------------------

    completeness = report.get("completeness_assessment")

    if isinstance(completeness, dict):

        dimensions = completeness.get("dimensions", {})

        if isinstance(dimensions, dict):

            unclear_dimensions = [
                dimension
                for dimension, details in dimensions.items()
                if isinstance(details, dict)
                and details.get("status") == "NEEDS_CLARIFICATION"
            ]

            missing_dimensions = [
                dimension
                for dimension, details in dimensions.items()
                if isinstance(details, dict)
                and details.get("status") == "MISSING"
            ]

            if unclear_dimensions:

                insights.append({
                    "category": "completeness",
                    "type": "improvement_pattern",
                    "title": "Some achievement details need clarification",
                    "description": (
                        "The following areas need clarification: "
                        + ", ".join(unclear_dimensions)
                        + "."
                    )
                })

            if missing_dimensions:

                insights.append({
                    "category": "completeness",
                    "type": "weakness",
                    "title": "Important achievement information is missing",
                    "description": (
                        "The following areas have missing information: "
                        + ", ".join(missing_dimensions)
                        + "."
                    )
                })

    # --------------------------------------------------
    # 5. Evidence patterns
    # --------------------------------------------------

    evidence = report.get("evidence_analysis")

    if isinstance(evidence, dict):

        claims = evidence.get("claim_assessments", [])

        if isinstance(claims, list):

            unsupported_count = sum(
                1
                for claim in claims
                if isinstance(claim, dict)
                and claim.get("support_status") == "Unsupported"
            )

            weak_count = sum(
                1
                for claim in claims
                if isinstance(claim, dict)
                and claim.get("support_status") == "Weak Relevance"
            )

            if unsupported_count:

                insights.append({
                    "category": "evidence",
                    "type": "weakness",
                    "title": "Some claims lack relevant supporting evidence",
                    "description": (
                        f"{unsupported_count} claim(s) were not supported "
                        "by the supplied evidence. Review them and provide "
                        "more relevant supporting information."
                    )
                })

            if weak_count:

                insights.append({
                    "category": "evidence",
                    "type": "improvement_pattern",
                    "title": "Some evidence has weak relevance",
                    "description": (
                        f"{weak_count} claim(s) have weakly relevant "
                        "evidence. Strengthen the connection between "
                        "the claims and their supporting information."
                    )
                })

    # --------------------------------------------------
    # 6. Actionable next steps

    action_by_category = {
        "overall_quality": (
            "Review each achievement and strengthen its action, "
            "specific contribution, and outcome without adding "
            "unsupported details."
        ),
        "recurring_strength": (
            "Preserve this strength across the resume and use concrete "
            "examples to demonstrate it."
        ),
        "recurring_weakness": (
            "Prioritize this dimension when revising the affected "
            "achievement statements."
        ),
        "measurable_impact": (
            "Add genuine measurements where available; if no metric "
            "exists, describe the observable qualitative outcome."
        ),
        "completeness": (
            "Collect the missing details from your own work records "
            "and clarify them before rewriting the achievement."
        ),
        "evidence": (
            "Review the exact claim against the supplied evidence and "
            "revise or supplement it only with information you can support."
        )
    }

    for insight in insights:
        insight["recommended_action"] = action_by_category.get(
            insight.get("category"),
            "Review this pattern and decide whether the achievement "
            "needs clarification or supporting information."
        )

    # 7. Final summary
    # --------------------------------------------------

    insight_counts = {
        "strengths": 0,
        "weaknesses": 0,
        "improvement_patterns": 0,
        "observations": 0
    }

    type_mapping = {
        "strength": "strengths",
        "weakness": "weaknesses",
        "improvement_pattern": "improvement_patterns",
        "observation": "observations"
    }

    for insight in insights:
        key = type_mapping.get(insight["type"])

        if key:
            insight_counts[key] += 1

    return {
        "insights_version": "1.1",
        "achievement_count": len(scored_achievements),
        "average_achievement_score": (
            round(sum(valid_scores) / len(valid_scores), 2)
            if valid_scores else None
        ),
        "dimension_averages": dimension_averages,
        "insight_counts": insight_counts,
        "total_insights": len(insights),
        "insights": insights,
        "human_review_required": True,
        "independently_verified": False
    }
