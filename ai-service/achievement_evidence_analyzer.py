import re
VALID_CLAIM_CATEGORIES = {
    "action",
    "technology",
    "problem",
    "impact",
    "scope"
}


def extract_achievement_claims(candidate_facts):
    """
    Extract individual achievement claims from candidate-provided facts.
    Supporting evidence is kept separate from the claims.
    """

    if not isinstance(candidate_facts, dict):
        raise ValueError("Candidate facts must be a dictionary.")

    invalid_categories = (
        set(candidate_facts.keys())
        - VALID_CLAIM_CATEGORIES
        - {"evidence"}
    )

    if invalid_categories:
        raise ValueError(
            f"Invalid fact categories: {sorted(invalid_categories)}"
        )

    claims = []

    for category, answer in candidate_facts.items():

        if not isinstance(answer, str):
            raise ValueError(
                f"Answer for '{category}' must be a string."
            )

        answer = answer.strip()

        if not answer:
            continue

        if category == "evidence":
            continue

        claims.append({
            "claim_category": category,
            "claim": answer,
            "source": "Candidate Provided"
        })

    return {
        "claims": claims,
        "total_claims": len(claims)
    }

STOPWORDS = {
    "a", "an", "and", "the", "on", "in", "of",
    "to", "for", "with", "by", "using", "was",
    "were", "is", "are", "this", "that"
}


def normalize_evidence_text(text):
    """
    Normalize text into meaningful tokens for comparison.

    Preserves original word forms to avoid unsafe stemming.
    """

    tokens = re.findall(
        r"\b[a-zA-Z0-9+#.]+\b",
        text.casefold()
    )

    return {
        token
        for token in tokens
        if token not in STOPWORDS
    }

def calculate_textual_relevance(claim, evidence):
    """
    Calculate textual overlap between a claim and its evidence.

    This measures textual relevance, not factual proof.
    """

    claim_tokens = normalize_evidence_text(claim)
    evidence_tokens = normalize_evidence_text(evidence)

    matching_terms = sorted(
        claim_tokens & evidence_tokens
    )

    if not claim_tokens:
        relevance_score = 0.0

    else:
        relevance_score = round(
            len(matching_terms) / len(claim_tokens),
            2
        )

    return {
        "relevance_score": relevance_score,
        "matching_terms": matching_terms,
        "claim_terms_count": len(claim_tokens),
        "evidence_terms_count": len(evidence_tokens)
    }

CATEGORY_EVIDENCE_INDICATORS = {
    "action": {
        "implementation", "developed", "built", "created",
        "code", "commit", "pull", "request", "deployment"
    },
    "technology": {
        "java", "python", "javascript", "spring", "fastapi",
        "sql", "postgresql", "framework", "library", "database"
    },
    "problem": {
        "error", "bug", "failure", "issue", "incident",
        "ticket", "crash", "latency", "bottleneck"
    },
    "impact": {
        "measurement", "measured", "benchmark", "before",
        "after", "performance", "testing", "response",
        "improvement", "reduction", "increase"
    },
    "scope": {
        "users", "customers", "clients", "employees",
        "requests", "transactions", "records", "analytics",
        "usage", "traffic", "logs"
    }
}


def assess_claim_evidence(claim, evidence):
    """
    Assess whether supplied evidence appears relevant
    to a particular achievement claim.

    Relevance does not establish factual verification.
    """

    category = claim["claim_category"]
    claim_text = claim["claim"]

    if not evidence:
        return {
            "support_status": "Unsupported",
            "relevance_score": 0.0,
            "matching_terms": [],
            "matching_category_indicators": [],
            "explanation": (
                "No supporting evidence was provided for this claim."
            ),
            "human_review_required": True,
            "independently_verified": False
        }

    relevance = calculate_textual_relevance(
        claim_text,
        evidence
    )

    evidence_tokens = normalize_evidence_text(evidence)

    category_indicators = normalize_evidence_text(
        " ".join(CATEGORY_EVIDENCE_INDICATORS[category])
    )

    matching_indicators = sorted(
        evidence_tokens & category_indicators
    )

    if matching_indicators:
        support_status = "Potentially Relevant"
        explanation = (
            "The evidence contains terms relevant to this "
            "claim category. Its actual support must be reviewed."
        )

    elif relevance["matching_terms"]:
        support_status = "Weak Relevance"
        explanation = (
            "Some claim terms appear in the evidence, but "
            "category-specific supporting indicators were not found."
        )

    else:
        support_status = "Unsupported"
        explanation = (
            "No meaningful textual relationship was identified "
            "between the claim and the supplied evidence."
        )

    return {
        "support_status": support_status,
        "relevance_score": relevance["relevance_score"],
        "matching_terms": relevance["matching_terms"],
        "matching_category_indicators": matching_indicators,
        "explanation": explanation,
        "human_review_required": True,
        "independently_verified": False
    }

def analyze_achievement_evidence(candidate_facts):
    """
    Analyze the relationship between candidate achievement
    claims and their supplied supporting evidence.

    This analyzer evaluates textual relevance only.
    It does not independently verify claims.
    """

    # Step 1: Extract individual claims.
    extraction = extract_achievement_claims(
        candidate_facts
    )

    claims = extraction["claims"]

    # Step 2: Retrieve supporting evidence.
    evidence = candidate_facts.get("evidence", "").strip()

    # Step 3: Assess each claim independently.
    claim_assessments = []

    for claim in claims:

        assessment = assess_claim_evidence(
            claim,
            evidence
        )

        claim_assessments.append({
            "claim_category": claim["claim_category"],
            "claim": claim["claim"],
            "evidence": evidence or None,
            **assessment
        })

    # Step 4: Summarize assessment results.
    status_counts = {
        "Potentially Relevant": 0,
        "Weak Relevance": 0,
        "Unsupported": 0
    }

    for assessment in claim_assessments:

        status = assessment["support_status"]

        status_counts[status] += 1

    return {
        "analysis_status": "Completed",
        "total_claims_analyzed": len(claim_assessments),
        "claim_assessments": claim_assessments,
        "status_summary": status_counts,
        "human_review_required": True,
        "independently_verified": False,
        "accuracy_notice": (
            "This analysis evaluates textual relevance between "
            "candidate claims and supplied evidence. It does not "
            "establish factual accuracy or independently verify "
            "the candidate's achievements."
        )
    }