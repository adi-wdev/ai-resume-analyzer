import re

from resume_section_parser import parse_resume_sections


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

RESPONSIBILITY_VERBS = [
    "manage",
    "managed",
    "manages",
    "managing",
    "maintain",
    "maintained",
    "maintains",
    "maintaining",
    "oversee",
    "oversaw",
    "oversees",
    "overseeing",
    "supervise",
    "supervised",
    "supervises",
    "supervising",
    "monitor",
    "monitored",
    "monitors",
    "monitoring",
    "administer",
    "administered",
    "administers",
    "administering"
]


# Sections that contain potential professional achievements.
ACHIEVEMENT_SECTIONS = {
    "experience",
    "projects",
    "achievements"
}


# Sections that indicate the resume has a recognized structure.
STRUCTURED_SECTIONS = {
    "summary",
    "education",
    "skills",
    "projects",
    "experience",
    "certifications",
    "achievements"
}


# Metric recognition patterns.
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
            "analyzed_statements": [],
            "quantified_achievements": [],
            "action_oriented_statements": [],
            "weak_statements": [],
            "strong_achievements": [],
            "moderate_statements": [],
            "statements_missing_metrics": [],
            "responsibilities": [],
            "responsibility_count": 0,

            "tasks": [],
            "task_count": 0,

            "accomplishments": [],
            "accomplishment_count": 0,

            "high_impact_accomplishments": [],
            "high_impact_count": 0,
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

    # Parse the resume using the existing section parser.
    sections = parse_resume_sections(resume_text)

    # Check whether the resume contains recognized section headings.
    has_structured_sections = any(
        section in sections
        for section in STRUCTURED_SECTIONS
    )

    # Select the appropriate lines for achievement analysis.
    if has_structured_sections:

        lines = []

        for section, section_lines in sections.items():

            if section in ACHIEVEMENT_SECTIONS:
                lines.extend(section_lines)

    else:

        # Preserve compatibility with resumes without section headings.
        lines = resume_text.splitlines()

    quantified_achievements = []
    action_oriented_statements = []
    weak_statements = []
    statements_missing_metrics = []
    strong_achievements = []
    moderate_statements = []
    responsibilities = []
    tasks = []
    accomplishments = []
    high_impact_accomplishments = []

    analyzed_statements = []
    seen_statements = set()

    for line in lines:

        statement = line.strip()

        # Ignore empty lines.
        if not statement:
            continue

        # Remove common bullet symbols.
        statement = re.sub(
            r"^[*\s•\-▪◦]+",
            "",
            statement
        ).strip()

        if not statement:
            continue

        # Normalize statements to detect exact duplicates.
        normalized_statement = re.sub(
            r"\s+",
            " ",
            statement
        ).strip().casefold()

        if normalized_statement in seen_statements:
            continue

        seen_statements.add(normalized_statement)

        lower_statement = statement.lower()

        # Detect action verbs.
        has_action_verb = any(
            re.search(
                r"\b" + re.escape(verb) + r"\b",
                lower_statement
            )
            for verb in ACTION_VERBS
        )

        # Detect weak phrases.
        has_weak_phrase = any(
            phrase in lower_statement
            for phrase in WEAK_PHRASES
        )

        # Detect measurable metrics.
        has_metric = bool(
            METRIC_PATTERN.search(statement)
        )

        # Ignore lines that don't describe an achievement.
        if not has_action_verb and not has_weak_phrase:
            continue

        analyzed_statements.append(statement)

        if has_action_verb:
            action_oriented_statements.append(statement)

        if has_metric and has_action_verb and not has_weak_phrase:
            quantified_achievements.append(statement)

        if has_weak_phrase:
            weak_statements.append(statement)

        # Classify achievement quality.
        if has_weak_phrase:
            pass

        elif has_action_verb and has_metric:
            strong_achievements.append(statement)

        elif has_action_verb:
            moderate_statements.append(statement)


        # Track statements that need measurable outcomes.
        if has_action_verb and not has_metric:
            statements_missing_metrics.append(statement)


        # Classify the contribution type.
        has_responsibility_verb = any(
            re.search(
                r"\b" + re.escape(verb) + r"\b",
                lower_statement
            )
            for verb in RESPONSIBILITY_VERBS
        )

        if has_weak_phrase:
            responsibilities.append(statement)

        elif has_action_verb and has_metric:

            metric_matches = METRIC_PATTERN.findall(statement)

            if len(metric_matches) >= 2:
                high_impact_accomplishments.append(statement)
            else:
                accomplishments.append(statement)

        elif has_responsibility_verb:
            responsibilities.append(statement)

        elif has_action_verb:
            tasks.append(statement)

    # Generate suggestions.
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

        "analyzed_statements": analyzed_statements,

        "quantified_achievements": quantified_achievements,

        "action_oriented_statements": action_oriented_statements,

        "weak_statements": weak_statements,

        "strong_achievements": strong_achievements,

        "moderate_statements": moderate_statements,

        "statements_missing_metrics": statements_missing_metrics,

        "responsibilities": responsibilities,
        "responsibility_count": len(responsibilities),

        "tasks": tasks,
        "task_count": len(tasks),

        "accomplishments": accomplishments,
        "accomplishment_count": len(accomplishments),

        "high_impact_accomplishments": high_impact_accomplishments,
        "high_impact_count": len(high_impact_accomplishments),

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