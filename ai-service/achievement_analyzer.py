import re


ACTION_VERBS = [
    "developed",
    "develop",
    "develops",
    "developing",
    "implement",
    "implements",
    "implementing",
    "create",
    "creates",
    "creating",
    "design",
    "designs",
    "designing",
    "build",
    "builds",
    "building",
    "improve",
    "improves",
    "improving",
    "optimize",
    "optimizes",
    "optimizing",
    "automate",
    "automates",
    "automating",
    "manage",
    "manages",
    "managing",
    "lead",
    "leads",
    "leading",
    "deliver",
    "delivers",
    "delivering",
    "integrate",
    "integrates",
    "integrating",
    "deploy",
    "deploys",
    "deploying",
    "implemented",
    "created",
    "designed",
    "built",
    "improved",
    "optimized",
    "automated",
    "managed",
    "led",
    "delivered",
    "increased",
    "reduced",
    "achieved",
    "integrated",
    "deployed",
    "engineered",
    "analyzed",
    "established",
    "generated",
    "processed",
    "launched"
]


WEAK_PHRASES = [
    "responsible for",
    "worked on",
    "helped with",
    "tasked with",
    "duties included",
    "involved in",
    "participated in"
]


METRIC_PATTERN = re.compile(
    r"(?:"
    # Percentages
    r"\b\d+(?:\.\d+)?\s*(?:%|\bpercent\b)"

    r"|"

    # Currency symbols
    r"[₹$€£]\s*\d+(?:,\d{3})*(?:\.\d+)?"
    r"(?:\s*(?:thousand|million|billion|lakh|lakhs|crore|crores))?"

    r"|"

    # Currency names and units
    r"\b\d+(?:,\d{3})*(?:\.\d+)?\s*"
    r"(?:INR|USD|EUR|GBP|rupees?|lakh|lakhs|crore|crores)\b"

    r"|"

    # Other measurable quantities
    r"\b\d+(?:,\d{3})*(?:\.\d+)?\s*"
    r"(?:(?:[A-Za-z]+\s+){0,3})?"
    r"(?:users?|customers?|projects?|applications?|"
    r"requests?|hours?|days?|weeks?|months?|years?|"
    r"employees?|clients?|records?|endpoints?|"
    r"milliseconds?|seconds?|transactions?|downloads?|"
    r"queries|query|sales|products?|services?|"
    r"tickets?|bugs?|errors?|reports?|teams?|"
    r"leads?|orders?|deployments?|tests?|"
    r"repositories|lines of code)\b"
    r"|"

    # Metric unit followed by a number
    r"\bdownloads?\s+by\s+\d+(?:,\d{3})*(?:\.\d+)?\b"
    r")",
    re.IGNORECASE
)


def analyze_achievement_quality(resume_text):

    if not resume_text or not resume_text.strip():
        return {
            "message": "Resume text cannot be empty.",
            "total_statements_analyzed": 0,
            "quantified_achievements": [],
            "action_oriented_statements": [],
            "weak_statements": [],
            "strong_achievements": [],
            "moderate_statements": [],
            "statements_missing_metrics": [],
            "quality_summary": {
                "quantified_count": 0,
                "action_oriented_count": 0,
                "weak_count": 0,
                "strong_count": 0,
                "moderate_count": 0,
                "missing_metrics_count": 0
            },
            "suggestions": []
        }

    lines = resume_text.splitlines()

    quantified_achievements = []
    action_oriented_statements = []
    weak_statements = []
    statements_missing_metrics = []
    strong_achievements = []
    moderate_statements = []

    analyzed_statements = []
    seen_statements = set()

    for line in lines:

        statement = line.strip()

        # Ignore empty lines
        if not statement:
            continue

        # Remove common bullet symbols
        statement = re.sub(
            r"^[\s•\-*▪◦]+",
            "",
            statement
        ).strip()

        if not statement:
            continue

        # Normalize statements to detect exact duplicates
        normalized_statement = re.sub(
            r"\s+",
            " ",
            statement
        ).strip().casefold()

        if normalized_statement in seen_statements:
            continue

        seen_statements.add(normalized_statement)

        lower_statement = statement.lower()

        has_action_verb = any(
            re.search(
                r"\b" + re.escape(verb) + r"\b",
                lower_statement
            )
            for verb in ACTION_VERBS
        )

        has_weak_phrase = any(
            phrase in lower_statement
            for phrase in WEAK_PHRASES
        )

        has_metric = bool(
            METRIC_PATTERN.search(statement)
        )

        # Ignore lines that don't appear to describe an achievement
        if not has_action_verb and not has_weak_phrase:
            continue

        analyzed_statements.append(statement)

        if has_action_verb:
            action_oriented_statements.append(statement)

        if has_metric and has_action_verb and not has_weak_phrase:
            quantified_achievements.append(statement)

        if has_weak_phrase:
            weak_statements.append(statement)

        # Classify achievement quality
        if has_weak_phrase:
            pass

        elif has_action_verb and has_metric:
            strong_achievements.append(statement)

        elif has_action_verb:
            moderate_statements.append(statement)

        if has_action_verb and not has_metric:
            statements_missing_metrics.append(statement)

    suggestions = []

    if not quantified_achievements:
        suggestions.append(
            "Add measurable results such as percentages, "
            "time saved, users served or performance improvements."
        )

    if weak_statements:
        suggestions.append(
            "Replace weak descriptions with specific action verbs "
            "that explain your actual contributions."
        )

    if not action_oriented_statements:
        suggestions.append(
            "Use action verbs to describe your work and contributions."
        )

    if statements_missing_metrics:
        suggestions.append(
            "Where possible, add measurable outcomes to "
            "action-oriented statements."
        )

    return {
        "message": "Achievement quality analysis completed.",
        "total_statements_analyzed": len(analyzed_statements),

        "quantified_achievements": quantified_achievements,

        "action_oriented_statements": action_oriented_statements,

        "weak_statements": weak_statements,
        "strong_achievements": strong_achievements,
        "moderate_statements": moderate_statements,

        "statements_missing_metrics": statements_missing_metrics,

        "quality_summary": {
            "quantified_count": len(quantified_achievements),
            "action_oriented_count": len(action_oriented_statements),
            "weak_count": len(weak_statements),
            "strong_count": len(strong_achievements),
            "moderate_count": len(moderate_statements),
            "missing_metrics_count": len(statements_missing_metrics)
        },

        "suggestions": suggestions
    }