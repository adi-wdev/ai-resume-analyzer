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
    source,
    priority_score,
    priority_reason,
    claim=None,
    evidence=None
):
    item = {
        "category": category,
        "priority": priority,
        "title": title,
        "description": description,
        "source": source,
        "priority_score": round(float(priority_score), 2),
        "priority_reason": priority_reason
    }

    # Include the actual claim/evidence context when the recommendation
    # originates from an evidence assessment.
    if claim is not None:
        item["claim"] = claim
    if evidence is not None:
        item["evidence"] = evidence

    recommendations.append(item)


def _priority_from_score(score):
    if score >= 55:
        return "HIGH"
    if score >= 35:
        return "MEDIUM"
    return "LOW"


def prioritize_achievement_improvements(report):
    """
    Generate a transparent, deterministic improvement plan.

    priority_score is a heuristic ranking aid (0-100), not a probability,
    factual confidence score, or verification result.
    """
    if not isinstance(report, dict):
        raise ValueError("report must be a dictionary.")

    recommendations = []

    # Higher weights reflect the practical importance of filling these
    # information gaps; they are product heuristics, not learned weights.
    dimension_weights = {
        "personal_ownership": 1.00,
        "technical_depth": 0.95,
        "problem_clarity": 0.80,
        "contribution_specificity": 0.95,
        "scope": 0.80,
        "impact": 1.00,
        "evidence_completeness": 1.00
    }

    # 1. Completeness-based priorities.
    completeness = report.get("completeness_assessment")
    if isinstance(completeness, dict):
        dimensions = completeness.get("dimensions", {})
        if isinstance(dimensions, dict):
            for dimension, details in dimensions.items():
                if not isinstance(details, dict):
                    continue

                status = details.get("status")
                if status not in ("MISSING", "NEEDS_CLARIFICATION"):
                    continue

                weight = dimension_weights.get(dimension, 0.75)
                base_score = 78 if status == "MISSING" else 58
                score = base_score * weight
                priority = (
                    "HIGH" if status == "MISSING"
                    else DIMENSION_PRIORITY.get(dimension, "MEDIUM")
                )
                recommendation = DIMENSION_RECOMMENDATIONS.get(
                    dimension,
                    "Provide additional information about this achievement."
                )

                if status == "MISSING":
                    title = f"Provide missing information: {dimension}"
                    reason = (
                        f"The {dimension.replace('_', ' ')} dimension is "
                        "marked missing, so completing it is a high-value "
                        "next step."
                    )
                else:
                    title = f"Clarify achievement information: {dimension}"
                    reason = (
                        f"The {dimension.replace('_', ' ')} dimension "
                        "needs clarification before the achievement can "
                        "be assessed more reliably."
                    )

                _add_recommendation(
                    recommendations,
                    category="completeness",
                    priority=priority,
                    title=title,
                    description=recommendation,
                    source=f"completeness_assessment.{dimension}",
                    priority_score=score,
                    priority_reason=reason
                )

    # 2. Evidence-based priorities retain the assessed claim and supplied
    # evidence so users can see exactly what needs review.
    evidence_analysis = report.get("evidence_analysis")
    if isinstance(evidence_analysis, dict):
        claims = evidence_analysis.get("claim_assessments", [])
        if isinstance(claims, list):
            for claim_result in claims:
                if not isinstance(claim_result, dict):
                    continue

                status = claim_result.get("support_status")
                category = claim_result.get("claim_category", "unknown")
                claim_text = claim_result.get("claim")
                evidence_text = claim_result.get("evidence")

                if status == "Unsupported":
                    score = 90
                    description = (
                        "The supplied evidence was assessed as unsupported "
                        "for this claim. Review the claim, add genuinely "
                        "relevant supporting information, or revise/remove "
                        "the claim if it cannot be substantiated. This is "
                        "not a finding that the claim is false."
                    )
                    reason = (
                        "The current evidence analysis found no adequate "
                        "supporting relationship for this claim."
                    )
                elif status == "Weak Relevance":
                    score = 68
                    description = (
                        "The supplied evidence has a weak relationship to "
                        "this claim. Explain how the evidence relates to "
                        "the result, or provide a more directly relevant "
                        "record."
                    )
                    reason = (
                        "The evidence appears only weakly connected to "
                        "the claim and needs human review."
                    )
                elif status == "Potentially Relevant":
                    score = 38
                    description = (
                        "The evidence may be relevant, but its relationship "
                        "to the claim should be reviewed by a person before "
                        "the claim is relied upon."
                    )
                    reason = (
                        "The evidence was classified as potentially "
                        "relevant, which still requires human assessment."
                    )
                else:
                    continue

                _add_recommendation(
                    recommendations,
                    category="evidence",
                    priority=(
                        "HIGH" if status == "Unsupported"
                        else "MEDIUM" if status == "Weak Relevance"
                        else "LOW"
                    ),
                    title=f"Review evidence for {category} claim",
                    description=description,
                    source=f"evidence_analysis.{category}",
                    priority_score=score,
                    priority_reason=reason,
                    claim=claim_text,
                    evidence=evidence_text
                )

    # 3. Achievement-quality priorities.
    analytics = report.get("achievement_analytics")
    if isinstance(analytics, dict):
        improvement_areas = analytics.get("improvement_areas", [])
        if isinstance(improvement_areas, list):
            for dimension in improvement_areas:
                if not isinstance(dimension, str):
                    continue

                normalized = dimension.replace("_", " ")
                score = 48 * dimension_weights.get(dimension, 0.75)
                _add_recommendation(
                    recommendations,
                    category="quality",
                    priority="MEDIUM",
                    title=f"Improve achievement {normalized}",
                    description=(
                        f"Strengthen the {normalized} of your achievement "
                        "with clearer, specific information that reflects "
                        "what you actually did and can support."
                    ),
                    source=f"achievement_analytics.{dimension}",
                    priority_score=score,
                    priority_reason=(
                        f"The analytics identified {normalized} as an "
                        "improvement area."
                    )
                )

    # Stable deterministic ordering: highest heuristic score first;
    # original insertion order breaks ties.
    recommendations.sort(
        key=lambda item: -item["priority_score"]
    )

    priority_counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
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
        "prioritization_version": "1.1",
        "scoring_note": (
            "Priority scores are heuristic ranking aids from 0 to 100; "
            "they are not probabilities, factual confidence scores, or "
            "verification results."
        ),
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
