import re


VALID_FACT_CATEGORIES = {
    "action",
    "technology",
    "problem",
    "impact",
    "scope",
    "evidence"
}


METRIC_PATTERN = re.compile(
    r"""
    \b\d+(?:\.\d+)?\s*%
    |
    [₹$€£]\s*\d[\d,]*(?:\.\d+)?
    |
    \b\d[\d,]*(?:\.\d+)?\s+
    (?:users?|customers?|clients?|employees?|teams?|
    applications?|projects?|apis?|requests?|transactions?|
    hours?|days?|weeks?|months?|years?|records?)
    \b
    """,
    re.IGNORECASE | re.VERBOSE
)


def validate_achievement_facts(original_statement, candidate_facts):

    if not isinstance(original_statement, str) or not original_statement.strip():
        raise ValueError("Original achievement statement cannot be empty.")

    if not isinstance(candidate_facts, dict):
        raise ValueError("Candidate facts must be a dictionary.")

    invalid_categories = set(candidate_facts.keys()) - VALID_FACT_CATEGORIES

    if invalid_categories:
        raise ValueError(
            f"Invalid fact categories: {sorted(invalid_categories)}"
        )

    normalized_original = " ".join(
        original_statement.casefold().split()
    )

    validated_facts = []
    review_flags = []

    for fact, answer in candidate_facts.items():

        if not isinstance(answer, str):
            raise ValueError(
                f"Answer for '{fact}' must be a string."
            )

        answer = answer.strip()

        if not answer:
            raise ValueError(
                f"Answer for '{fact}' cannot be empty."
            )

        normalized_answer = " ".join(
            answer.casefold().split()
        )

        STOPWORDS = {
            "a", "an", "and", "the", "on", "in", "of",
            "to", "for", "with", "by", "using"
        }

        answer_tokens = {
            token for token in re.findall(r"\b[\w+#.]+\b", normalized_answer)
            if token not in STOPWORDS
        }

        original_tokens = {
            token for token in re.findall(r"\b[\w+#.]+\b", normalized_original)
            if token not in STOPWORDS
        }

        matching_tokens = answer_tokens & original_tokens

        if normalized_answer in normalized_original:
            comparison_status = "Mentioned in Original Statement"
        elif matching_tokens:
            comparison_status = "Partially Mentioned in Original Statement"
        else:
            comparison_status = "Not Found in Original Statement"

        contains_metrics = bool(
            METRIC_PATTERN.search(answer)
        )


        fact_result = {
            "fact": fact,
            "candidate_answer": answer,
            "source": "Candidate Provided",
            "comparison_status": comparison_status,
            "independently_verified": False,
            "contains_metrics": contains_metrics,
            "requires_evidence_review": contains_metrics
        }

        if comparison_status == "Not Found in Original Statement":
            review_flags.append({
                "fact": fact,
                "issue": "Information not found in original resume statement.",
                "severity": "Review Required"
            })

        if contains_metrics:
            review_flags.append({
                "fact": fact,
                "issue": "Numerical claim requires supporting evidence.",
                "severity": "Evidence Required"
            })

        validated_facts.append(fact_result)

    return {
        "original_statement": original_statement.strip(),
        "total_facts_reviewed": len(validated_facts),
        "validated_facts": validated_facts,
        "review_flags": review_flags,
        "total_review_flags": len(review_flags),
        "validation_status": (
            "Review Required" if review_flags
            else "No Structural Issues Detected"
        ),
        "accuracy_notice": (
            "This engine checks structure and compares statements. "
            "It does not independently verify the truth of candidate claims."
        )
    }