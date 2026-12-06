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

        if not answer or category == "evidence":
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
    Calculate direct textual overlap between a claim and its evidence.

    This measures lexical relevance, not factual proof.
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


# Deliberately limited technical-language relationships.
# These relationships indicate topical similarity only; they do not
# establish that the evidence proves the achievement.
SEMANTIC_CONCEPT_PATTERNS = {
    "performance": (
        r"\bperformance\b",
        r"\bresponse\s+times?\b",
        r"\bprocessing\s+times?\b",
        r"\bexecution\s+times?\b",
        r"\blatenc(?:y|ies)\b",
        r"\bthroughput\b",
        r"\bspeed\b"
    ),
    "measurement": (
        r"\bmeasur(?:e|ed|es|ing|ement|ements)\b",
        r"\bmetrics?\b",
        r"\bbenchmark(?:ed|ing|s)?\b"
    )
}


def extract_semantic_concepts(text):
    """
    Identify a small set of explicitly defined technical concepts.

    This is intentionally conservative and is not a general-purpose
    semantic or language-understanding model.
    """

    normalized = text.casefold()
    concepts = set()

    for concept, patterns in SEMANTIC_CONCEPT_PATTERNS.items():
        if any(
            re.search(pattern, normalized, re.IGNORECASE)
            for pattern in patterns
        ):
            concepts.add(concept)

    return concepts


def calculate_semantic_relevance(claim, evidence):
    """
    Identify shared, explicitly mapped concepts between claim and evidence.

    A semantic match contributes a small relevance signal only.
    """

    claim_concepts = extract_semantic_concepts(claim)
    evidence_concepts = extract_semantic_concepts(evidence)

    matching_concepts = sorted(
        claim_concepts & evidence_concepts
    )

    # A semantic-only match is deliberately capped at a low score.
    if matching_concepts:
        relevance_score = min(
            0.20,
            round(0.20 * len(matching_concepts), 2)
        )
    else:
        relevance_score = 0.0

    return {
        "semantic_relevance_score": relevance_score,
        "semantic_matching_concepts": matching_concepts,
        "claim_concepts": sorted(claim_concepts),
        "evidence_concepts": sorted(evidence_concepts)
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
    Assess whether supplied evidence appears relevant to a claim.

    Direct lexical overlap and a small, explicit semantic mapping are
    considered. Relevance does not establish factual verification.
    """

    category = claim["claim_category"]
    claim_text = claim["claim"]

    if not evidence:
        return {
            "support_status": "Unsupported",
            "relevance_score": 0.0,
            "matching_terms": [],
            "matching_category_indicators": [],
            "semantic_matching_concepts": [],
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

    semantic_relevance = calculate_semantic_relevance(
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

    # Keep the public score informative while preserving the existing
    # lexical score whenever it is stronger than the semantic signal.
    combined_relevance_score = max(
        relevance["relevance_score"],
        semantic_relevance["semantic_relevance_score"]
    )

    has_direct_overlap = bool(relevance["matching_terms"])
    has_semantic_overlap = bool(
        semantic_relevance["semantic_matching_concepts"]
    )

    if matching_indicators and has_direct_overlap:
        support_status = "Potentially Relevant"
        explanation = (
            "The evidence contains claim-related terms and "
            "category-specific indicators. Its actual support must "
            "still be reviewed."
        )

    elif matching_indicators or has_direct_overlap or has_semantic_overlap:
        support_status = "Weak Relevance"

        if has_semantic_overlap and not has_direct_overlap:
            explanation = (
                "The evidence shares a mapped technical concept with "
                "the claim, but has no direct textual overlap. More "
                "specific supporting information is needed."
            )
        elif matching_indicators and not has_direct_overlap:
            explanation = (
                "The evidence contains terms relevant to this claim "
                "category, but does not directly overlap with the claim. "
                "More specific supporting information is needed."
            )
        else:
            explanation = (
                "Some claim terms appear in the evidence, but "
                "category-specific supporting indicators were not found."
            )

    else:
        support_status = "Unsupported"
        explanation = (
            "No meaningful textual or mapped-concept relationship "
            "was identified between the claim and the supplied evidence."
        )

    return {
        "support_status": support_status,
        "relevance_score": combined_relevance_score,
        "matching_terms": relevance["matching_terms"],
        "matching_category_indicators": matching_indicators,
        "semantic_matching_concepts": (
            semantic_relevance["semantic_matching_concepts"]
        ),
        "explanation": explanation,
        "human_review_required": True,
        "independently_verified": False
    }


def analyze_achievement_evidence(candidate_facts):
    """
    Analyze the relationship between candidate achievement claims
    and their supplied supporting evidence.

    This analyzer evaluates textual and limited mapped-concept relevance.
    It does not independently verify claims.
    """

    extraction = extract_achievement_claims(candidate_facts)
    claims = extraction["claims"]

    evidence_value = candidate_facts.get("evidence", "")

    if not isinstance(evidence_value, str):
        raise ValueError("Answer for 'evidence' must be a string.")

    evidence = evidence_value.strip()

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

    status_counts = {
        "Potentially Relevant": 0,
        "Weak Relevance": 0,
        "Unsupported": 0
    }

    for assessment in claim_assessments:
        status_counts[assessment["support_status"]] += 1

    return {
        "analysis_status": "Completed",
        "total_claims_analyzed": len(claim_assessments),
        "claim_assessments": claim_assessments,
        "status_summary": status_counts,
        "human_review_required": True,
        "independently_verified": False,
        "accuracy_notice": (
            "This analysis evaluates textual and limited mapped-concept "
            "relevance between candidate claims and supplied evidence. "
            "It does not establish factual accuracy or independently "
            "verify the candidate's achievements."
        )
    }
