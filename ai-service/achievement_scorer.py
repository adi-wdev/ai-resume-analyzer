import re


SCORING_WEIGHTS = {
    "action_strength": 20,
    "measurable_impact": 25,
    "specificity": 20,
    "scope": 15,
    "business_impact": 10,
    "evidence_quality": 10
}


ACTION_VERBS = [
    "develop", "developed", "developing",
    "create", "created", "creating",
    "design", "designed", "designing",
    "build", "built", "building",
    "improve", "improved", "improving",
    "optimize", "optimized", "optimizing",
    "automate", "automated", "automating",
    "manage", "managed", "managing",
    "lead", "led", "leading",
    "deliver", "delivered", "delivering",
    "increase", "increased", "increasing",
    "reduce", "reduced", "reducing",
    "achieve", "achieved", "achieving",
    "integrate", "integrated", "integrating",
    "deploy", "deployed", "deploying",
    "engineer", "engineered", "engineering",
    "analyze", "analyzed", "analyzing",
    "generate", "generated", "generating",
    "process", "processed", "processing",
    "launch", "launched", "launching"
]


WEAK_PHRASES = [
    "responsible for",
    "worked on",
    "helped with",
    "involved in",
    "participated in",
    "tasked with"
]


METRIC_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:%|percent)(?!\w)"
    r"|[₹$€£]\s*\d+(?:,\d{3})*(?:\.\d+)?"
    r"|\b\d+(?:,\d{3})*(?:\.\d+)?\s*"
    r"(?:hours?|days?|milliseconds?|seconds?)\b",
    re.IGNORECASE
)

NON_FINANCIAL_METRIC_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:%|percent)(?!\w)"
    r"|\b\d+(?:,\d{3})*(?:\.\d+)?\s*"
    r"(?:hours?|days?|milliseconds?|seconds?)\b",
    re.IGNORECASE
)

FINANCIAL_RESPONSIBILITY_PATTERN = re.compile(
    r"\b(?:managed|oversaw|administered|handled|"
    r"was responsible for)\b.{0,60}\b"
    r"(?:budget|funds|financial allocation)\b",
    re.IGNORECASE
)

FINANCIAL_OUTCOME_PATTERN = re.compile(
    r"\b(?:generated|increased|grew|earned)\b.{0,50}"
    r"\b(?:revenue|sales|profit|income)\b"
    r"|\b(?:reduced|decreased|lowered|cut)\b.{0,50}"
    r"\b(?:costs?|expenses?|spending)\b"
    r"|\b(?:saved|generated|earned)\b.{0,30}"
    r"[₹$€£]\s*\d",
    re.IGNORECASE
)

SCOPE_PATTERN = re.compile(
    r"\b\d+(?:,\d{3})*(?:\.\d+)?\s*"
    r"(?:users?|customers?|clients?|employees?|"
    r"teams?|applications?|systems?|projects?|"
    r"endpoints?|transactions?|requests?)\b",
    re.IGNORECASE
)


BUSINESS_TERMS = [
    "revenue",
    "sales",
    "profit",
    "cost reduction",
    "cost savings",
    "customer satisfaction",
    "customer retention",
    "conversion rate",
    "operational efficiency",
    "productivity",
    "process efficiency",
    "business growth",
    "operational costs",
    "market share"
]


SPECIFICITY_TERMS = [
    "api",
    "application",
    "applications",
    "platform",
    "database",
    "databases",
    "system",
    "systems",
    "website",
    "websites",
    "software",
    "service",
    "services",
    "performance",
    "response time",
    "revenue",
    "cost",
    "costs",
    "users",
    "customers"
]

EVIDENCE_INDICATORS = [
    "measured using",
    "according to",
    "based on analytics",
    "verified through",
    "tested using",
    "benchmarked against",
    "tracked using",
    "monitoring data",
    "performance testing",
    "user feedback"
]

UNRELIABLE_EVIDENCE_INDICATORS = [
    "personal estimate",
    "my estimate",
    "not verified",
    "unverified",
    "not validated",
    "not measured",
    "without verification",
    "unconfirmed",
    "approximately guessed"
]

def score_achievement(statement):

    if not statement or not statement.strip():
        return {
            "score": 0,
            "rating": "Not Analyzed",
            "dimensions": {
                dimension: 0
                for dimension in SCORING_WEIGHTS
            },
            "explanations": [
                "No achievement statement was provided."
            ]
        }

    text = statement.strip()
    lower_text = text.lower()

    dimensions = {}
    explanations = []

    # 1. Action strength
    has_action = any(
        re.search(
            r"\b" + re.escape(verb) + r"\b",
            lower_text
        )
        for verb in ACTION_VERBS
    )

    has_weak_phrase = any(
        phrase in lower_text
        for phrase in WEAK_PHRASES
    )

    if has_action and not has_weak_phrase:
        dimensions["action_strength"] = 100
        explanations.append(
            "The statement uses a recognized action verb."
        )
    elif has_action:
        dimensions["action_strength"] = 40
        explanations.append(
            "The statement contains both an action verb "
            "and weak descriptive language."
        )
    else:
        dimensions["action_strength"] = 0
        explanations.append(
            "A stronger action verb could improve this statement."
        )

    # 2. Measurable impact
    metrics = METRIC_PATTERN.findall(text)

    has_financial_responsibility = bool(
        FINANCIAL_RESPONSIBILITY_PATTERN.search(text)
    )

    if has_financial_responsibility:
        has_financial_outcome = bool(
            FINANCIAL_OUTCOME_PATTERN.search(text)
        )

        if not has_financial_outcome:
            metrics = NON_FINANCIAL_METRIC_PATTERN.findall(text)

    if metrics:
        dimensions["measurable_impact"] = 100
        explanations.append(
            "The statement includes a measurable result."
        )
    else:
        dimensions["measurable_impact"] = 0
        explanations.append(
            "No recognizable measurable result was found."
        )

    # 3. Specificity
    specificity_matches = [
        term for term in SPECIFICITY_TERMS
        if re.search(
            r"\b" + re.escape(term) + r"\b",
            lower_text
        )
    ]

    if len(specificity_matches) >= 2:
        dimensions["specificity"] = 100
        explanations.append(
            "The statement identifies specific technologies, "
            "systems or outcomes."
        )
    elif len(specificity_matches) == 1:
        dimensions["specificity"] = 60
        explanations.append(
            "The statement includes some contextual detail."
        )
    else:
        dimensions["specificity"] = 20
        explanations.append(
            "More details about the work would improve specificity."
        )

    # 4. Scope
    scope_matches = SCOPE_PATTERN.findall(text)

    if scope_matches:
        dimensions["scope"] = 100
        explanations.append(
            "The statement identifies the scale of the work."
        )
    else:
        dimensions["scope"] = 0
        explanations.append(
            "The scope of the work is not explicitly quantified."
        )

    # 5. Business impact
    business_matches = [
        term for term in BUSINESS_TERMS
        if re.search(
            r"\b" + re.escape(term) + r"\b",
            lower_text
        )
    ]

    if business_matches:
        dimensions["business_impact"] = 100
        explanations.append(
            "The statement references a business-related outcome."
        )
    else:
        dimensions["business_impact"] = 0
        explanations.append(
            "No explicit business impact was identified."
        )

    # 6. Evidence quality

    has_explicit_evidence = any(
        indicator in lower_text
        for indicator in EVIDENCE_INDICATORS
    )

    has_unreliable_evidence = any(
        indicator in lower_text
        for indicator in UNRELIABLE_EVIDENCE_INDICATORS
    )

    if has_unreliable_evidence:
        dimensions["evidence_quality"] = 20
        explanations.append(
            "The statement contains an unverified or self-estimated claim."
        )

    elif has_explicit_evidence and metrics and has_action:
        dimensions["evidence_quality"] = 100
        explanations.append(
            "The achievement includes a measurable result and an explicit evidence source."
        )

    elif metrics and has_action and not has_weak_phrase:
        dimensions["evidence_quality"] = 70
        explanations.append(
            "The achievement includes a measurable result, but no explicit evidence source."
        )

    elif metrics or has_action:
        dimensions["evidence_quality"] = 40
        explanations.append(
            "Some supporting information exists, but stronger evidence is needed."
        )

    else:
        dimensions["evidence_quality"] = 0
        explanations.append(
            "The statement lacks clear action and measurable evidence."
        )

    # Calculate weighted score.
    score = sum(
        dimensions[dimension] * weight
        for dimension, weight in SCORING_WEIGHTS.items()
    ) / 100

    score = round(score, 2)

    # Determine rating.
    if score >= 80:
        rating = "Excellent"
    elif score >= 60:
        rating = "Strong"
    elif score >= 40:
        rating = "Moderate"
    else:
        rating = "Needs Improvement"

    return {
        "score": score,
        "rating": rating,
        "dimensions": dimensions,
        "explanations": explanations
    }