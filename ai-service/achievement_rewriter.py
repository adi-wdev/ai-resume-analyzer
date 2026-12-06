VALID_FACT_CATEGORIES = {
    "action",
    "technology",
    "problem",
    "impact",
    "scope",
    "evidence"
}


def clean_fact(value):
    """Clean whitespace and trailing punctuation without changing meaning."""
    return value.strip().rstrip(" .;,")


def normalize_fragment(value):
    """Normalize sentence fragments while preserving acronyms."""
    words = value.split()

    if not words:
        return value

    first_word = words[0]

    if len(first_word) > 1 and first_word.isupper():
        return value

    return value[0].lower() + value[1:]


def build_claim_evidence_reviews(cleaned_facts, evidence_analysis):
    """
    Connect candidate-provided claims with their evidence assessments.

    Textual relevance is not treated as factual verification.
    """

    assessments_by_category = {}

    if isinstance(evidence_analysis, dict):

        for assessment in evidence_analysis.get(
            "claim_assessments", []
        ):

            category = assessment.get("claim_category")

            if category:
                assessments_by_category[category] = assessment

    reviews = []

    for category in (
        "action",
        "technology",
        "problem",
        "impact",
        "scope"
    ):

        if category not in cleaned_facts:
            continue

        assessment = assessments_by_category.get(category)

        if assessment is None:

            support_status = "Unsupported"
            relevance_score = 0.0
            matching_terms = []
            explanation = (
                "No evidence assessment was available for this claim."
            )

        else:

            support_status = assessment.get(
                "support_status",
                "Unsupported"
            )

            relevance_score = assessment.get(
                "relevance_score",
                0.0
            )

            matching_terms = assessment.get(
                "matching_terms",
                []
            )

            explanation = assessment.get(
                "explanation",
                "Evidence requires human review."
            )

        reviews.append({
            "claim_category": category,
            "claim": cleaned_facts[category],
            "support_status": support_status,
            "relevance_score": relevance_score,
            "matching_terms": matching_terms,
            "explanation": explanation,
            "human_review_required": True,
            "independently_verified": False
        })

    return reviews


def rewrite_achievement(candidate_facts, evidence_analysis=None):

    if not isinstance(candidate_facts, dict):
        raise ValueError("Candidate facts must be a dictionary.")

    invalid_categories = (
        set(candidate_facts.keys()) - VALID_FACT_CATEGORIES
    )

    if invalid_categories:
        raise ValueError(
            f"Invalid fact categories: {sorted(invalid_categories)}"
        )

    cleaned_facts = {}

    for fact, answer in candidate_facts.items():

        if not isinstance(answer, str):
            raise ValueError(
                f"Answer for '{fact}' must be a string."
            )

        cleaned_answer = clean_fact(answer)

        if cleaned_answer:
            cleaned_facts[fact] = cleaned_answer

    claim_reviews = build_claim_evidence_reviews(
        cleaned_facts,
        evidence_analysis
    )

    claims_requiring_review = [
        review["claim_category"]
        for review in claim_reviews
        if review["human_review_required"]
    ]

    evidence_review_summary = {
        "Potentially Relevant": 0,
        "Weak Relevance": 0,
        "Unsupported": 0
    }

    for review in claim_reviews:

        status = review["support_status"]

        if status in evidence_review_summary:
            evidence_review_summary[status] += 1

    # A personal contribution is essential.
    if "action" not in cleaned_facts:

        return {
            "rewrite_status": "Insufficient Information",
            "original_facts": cleaned_facts,
            "improved_statement": None,
            "missing_information": [
                "A clear description of the candidate's personal contribution."
            ],
            "evidence_context": cleaned_facts.get("evidence"),
            "claim_evidence_reviews": claim_reviews,
            "claims_requiring_human_review": claims_requiring_review,
            "evidence_review_summary": evidence_review_summary,
            "evidence_review_status": "Human Review Required",
            "independently_verified": False,
            "accuracy_notice": (
                "An achievement cannot be generated without "
                "a clear description of the candidate's contribution."
            )
        }

    # Preserve the candidate's actual contribution.
    statement = cleaned_facts["action"]

    if "technology" in cleaned_facts:

        statement += f" using {cleaned_facts['technology']}"

    if "problem" in cleaned_facts:

        problem = normalize_fragment(cleaned_facts["problem"])

        statement += f", focusing on {problem}"

    if "impact" in cleaned_facts:

        impact = normalize_fragment(cleaned_facts["impact"])

        statement += f". Reported outcome: {impact}"

    if "scope" in cleaned_facts:

        scope = normalize_fragment(cleaned_facts["scope"])

        statement += f". Reported scope: {scope}"

    statement = statement.rstrip(" .") + "."

    return {
        "rewrite_status": "Draft Generated",
        "original_facts": cleaned_facts,
        "improved_statement": statement,
        "missing_information": [],
        "evidence_context": cleaned_facts.get("evidence"),
        "claim_evidence_reviews": claim_reviews,
        "claims_requiring_human_review": claims_requiring_review,
        "evidence_review_summary": evidence_review_summary,
        "evidence_review_status": "Human Review Required",
        "independently_verified": False,
        "accuracy_notice": (
            "The draft preserves candidate-provided claims without "
            "inventing achievements, metrics or outcomes. Each claim "
            "has an associated textual evidence assessment. Textual "
            "relevance does not establish factual accuracy. All claims "
            "require human review before being used in a resume."
        )
    }
