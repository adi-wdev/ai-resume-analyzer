import re

"""
Achievement Completeness Assessor

Evaluates whether an achievement statement contains sufficient
information across seven important dimensions.

This module assesses information completeness, not factual accuracy.

It does not independently verify candidate-provided claims.
"""

IMPACT_OUTCOME_PATTERN = re.compile(
    r"\b("
    r"increased|decreased|reduced|improved|"
    r"saved|generated|achieved|accelerated|"
    r"eliminated|minimized|maximized|boosted|"
    r"lowered|grew|cut|raised|delivered|"
    r"faster|slower|shorter|longer|"
    r"higher|lower|better|worse"
    r")\b",
    re.IGNORECASE
)


IMPACT_METRIC_PATTERN = re.compile(
    r"("
    r"\d+(?:\.\d+)?\s*%"
    r"|[$₹€£]\s*\d[\d,.]*"
    r"|\d+(?:\.\d+)?\s*"
    r"(?:"
    r"ms|milliseconds|seconds|minutes|hours|days|"
    r"users|customers|requests|transactions|"
    r"downloads|leads|sales|revenue|"
    r"applications|api endpoints"
    r")\b"
    r")",
    re.IGNORECASE
)


EVIDENCE_METHOD_PATTERN = re.compile(
    r"\b("
    r"benchmark(?:ed|ing)?|"
   r"performance test(?:s|ing)?|"
    r"unit tests?|"
    r"integration tests?|"
    r"automated tests?|"
    r"test results?|"
    r"application logs?|"
    r"server logs?|"
    r"monitoring reports?|"
    r"analytics reports?|"
    r"dashboards?|"
    r"surveys?|"
    r"experiments?|"
    r"a/b tests?|"
    r"database queries|"
    r"recorded measurements?|"
    r"measured using|"
    r"tracked using|"
    r"evaluated using"
    r")\b",
    re.IGNORECASE
)

VALID_FACT_CATEGORIES = {
    "action",
    "technology",
    "problem",
    "impact",
    "scope",
    "evidence"
}


STATUS_PRESENT = "PRESENT"
STATUS_NEEDS_CLARIFICATION = "NEEDS_CLARIFICATION"
STATUS_MISSING = "MISSING"


VAGUE_PHRASES = [
    "worked on",
    "helped with",
    "involved in",
    "responsible for",
    "participated in",
    "various tasks",
    "multiple things",
    "different activities",
    "some improvements",
    "better performance",
    "significant improvement"
]


GENERIC_TECHNOLOGIES = {
    "programming",
    "coding",
    "development",
    "software",
    "technology",
    "technologies",
    "tools"
}

TECHNICAL_APPLICATION_PATTERN = re.compile(
    r"\b("
    r"used|utilized|applied|"
    r"built|developed|implemented|"
    r"designed|architected|"
    r"integrated|configured|"
    r"deployed|optimized|"
    r"debugged|automated|"
    r"maintained|migrated|"
    r"secured|refactored|"
    r"engineered|"
    r"containerized"
    r")\b",
    re.IGNORECASE
)

CONTRIBUTION_DETAIL_PATTERN = re.compile(
    r"\b("
    r"authentication|authorization|"
    r"jwt|oauth|"
    r"api endpoints?|rest apis?|"
    r"database schema|database indexing|"
    r"database queries|sql queries|"
    r"caching|"
    r"input validation|"
    r"error handling|"
    r"unit testing|integration testing|"
    r"automated testing|"
    r"payment integration|"
    r"file upload|"
    r"data processing|"
    r"deployment pipeline|"
    r"ci/cd|"
    r"microservices|"
    r"role-based access control|"
    r"performance optimization|"
    r"security controls"
    r")\b",
    re.IGNORECASE
)

GENERIC_SCOPE_TERMS = {
    "large scale",
    "many users",
    "multiple users",
    "several users",
    "large number",
    "high volume"
}

SCOPE_QUANTITY_PATTERN = re.compile(
    r"\b\d+(?:,\d{3})*(?:\.\d+)?\s*"
    r"(?:"
    r"users?|customers?|clients?|"
    r"rest api endpoints?|api endpoints?|endpoints?|apis?|"
    r"transactions?|requests?|"
    r"projects?|applications?|"
    r"developers?|engineers?|"
    r"team members?|"
    r"employees?|"
    r"departments?|"
    r"services?|"
    r"databases?|"
    r"modules?|"
    r"websites?|"
    r"products?|"
    r"records?|"
    r"files?|"
    r"systems?|"
    r"servers?|"
    r"locations?|"
    r"branches?|"
    r"companies?|"
    r"organizations?"
    r")\b",
    re.IGNORECASE
)

GENERIC_EVIDENCE_TERMS = {
    "testing",
    "results",
    "performance",
    "evaluation",
    "measured",
    "analysis"
}


DIMENSION_CONFIG = {

    "personal_ownership": {
        "source_fact": "action",
        "question": (
            "What exactly did you personally contribute "
            "to this achievement?"
        )
    },

    "technical_depth": {
        "source_fact": "technology",
        "question": (
            "Which specific technologies, tools or technical "
            "approaches did you use, and how?"
        )
    },

    "problem_clarity": {
        "source_fact": "problem",
        "question": (
            "What specific problem or challenge were you "
            "trying to solve?"
        )
    },

    "contribution_specificity": {
        "source_fact": "action",
        "question": (
            "Can you explain the specific tasks, implementation "
            "steps or decisions you personally handled?"
        )
    },

    "scope": {
        "source_fact": "scope",
        "question": (
            "What was the scale of your work, such as users, "
            "APIs, transactions, projects or team members?"
        )
    },

    "impact": {
        "source_fact": "impact",
        "question": (
            "What outcome did your work achieve? Can you provide "
            "a measurable result if one was recorded?"
        )
    },

    "evidence_completeness": {
        "source_fact": "evidence",
        "question": (
            "How was the result measured or evaluated? "
            "What supporting information is available?"
        )
    }
}


def normalize_fact(value):
    """
    Normalize a candidate-provided fact.
    """

    if not isinstance(value, str):
        return ""

    return " ".join(value.strip().split())


def contains_vague_language(text):
    """
    Detect common vague expressions.
    """

    normalized = text.casefold()

    return any(
        phrase in normalized
        for phrase in VAGUE_PHRASES
    )


def contains_number(text):
    """
    Identify whether the supplied information contains a number.
    """

    import re

    return bool(
        re.search(r"\d+(?:\.\d+)?", text)
    )


def assess_personal_ownership(action):
    if not action:
        return STATUS_MISSING, (
            "No information about the candidate's personal action "
            "was provided."
        )

    if contains_vague_language(action):
        return STATUS_NEEDS_CLARIFICATION, (
            "The contribution is described using vague language. "
            "The candidate's personal responsibility needs clarification."
        )

    return STATUS_PRESENT, (
        "A candidate-provided action or contribution is described. "
        "Actual ownership has not been independently verified."
    )


def assess_technical_depth(technology):

    if not technology:
        return STATUS_MISSING, (
            "No technologies, tools or technical approaches were provided."
        )

    normalized = technology.casefold()

    if normalized in GENERIC_TECHNOLOGIES:
        return STATUS_NEEDS_CLARIFICATION, (
            "The technical information is too general to establish "
            "what technologies or approaches were used."
        )

    has_application_context = bool(
        TECHNICAL_APPLICATION_PATTERN.search(technology)
    )

    if not has_application_context:
        return STATUS_NEEDS_CLARIFICATION, (
            "Technologies are mentioned, but their practical application "
            "or technical implementation is not explained."
        )

    return STATUS_PRESENT, (
        "The candidate has described applying technologies or "
        "technical approaches in their work. Actual technical "
        "proficiency has not been independently verified."
    )


def assess_problem_clarity(problem):
    if not problem:
        return STATUS_MISSING, (
            "The problem or challenge addressed by the work "
            "has not been described."
        )

    if contains_vague_language(problem):
        return STATUS_NEEDS_CLARIFICATION, (
            "The problem description contains vague language "
            "and needs a more concrete explanation."
        )

    if len(problem.split()) < 4:
        return STATUS_NEEDS_CLARIFICATION, (
            "The problem description is too brief to establish "
            "the specific challenge."
        )

    return STATUS_PRESENT, (
        "A problem or challenge has been described."
    )


def assess_contribution_specificity(action):

    if not action:
        return STATUS_MISSING, (
            "No description of the candidate's contribution was provided."
        )

    if contains_vague_language(action):
        return STATUS_NEEDS_CLARIFICATION, (
            "The contribution lacks sufficiently specific "
            "implementation details."
        )

    has_implementation_detail = bool(
        CONTRIBUTION_DETAIL_PATTERN.search(action)
    )

    if not has_implementation_detail:
        return STATUS_NEEDS_CLARIFICATION, (
            "The action describes general development activity, "
            "but does not identify a sufficiently specific task, "
            "implementation component or engineering contribution."
        )

    return STATUS_PRESENT, (
        "The candidate has described a recognizable implementation "
        "task or engineering contribution. Actual ownership and "
        "technical quality have not been independently verified."
    )


def assess_scope(scope):

    if not scope:
        return STATUS_MISSING, (
            "No information about the scale or reach of the work "
            "was provided."
        )

    normalized = scope.casefold()

    if normalized in GENERIC_SCOPE_TERMS:
        return STATUS_NEEDS_CLARIFICATION, (
            "The scope is described generally without enough "
            "specific information about its scale."
        )

    has_quantified_scope = bool(
        SCOPE_QUANTITY_PATTERN.search(scope)
    )

    if not has_quantified_scope:
        return STATUS_NEEDS_CLARIFICATION, (
            "The scope does not contain a recognizable quantity "
            "associated with users, systems, projects, APIs, "
            "team members or another measurable unit."
        )

    return STATUS_PRESENT, (
        "Quantitative scope information has been provided "
        "with an identifiable unit. Its accuracy has not "
        "been independently verified."
    )


def assess_impact(impact):

    if not impact:
        return STATUS_MISSING, (
            "No outcome or impact was provided."
        )

    if contains_vague_language(impact):
        return STATUS_NEEDS_CLARIFICATION, (
            "The outcome is described vaguely and needs "
            "a clearer explanation."
        )

    has_outcome = bool(
        IMPACT_OUTCOME_PATTERN.search(impact)
    )

    has_metric = bool(
        IMPACT_METRIC_PATTERN.search(impact)
    )

    if not has_outcome:
        return STATUS_NEEDS_CLARIFICATION, (
            "The statement does not clearly describe an "
            "improvement, reduction, increase or other outcome."
        )

    if not has_metric:
        return STATUS_NEEDS_CLARIFICATION, (
            "An outcome has been described, but a measurable "
            "result has not been provided."
        )

    return STATUS_PRESENT, (
        "A quantified outcome has been described. "
        "Its accuracy and attribution have not been independently verified."
    )


def assess_evidence_completeness(evidence):

    if not evidence:
        return STATUS_MISSING, (
            "No supporting measurement or evaluation context "
            "was provided."
        )

    if contains_vague_language(evidence):
        return STATUS_NEEDS_CLARIFICATION, (
            "The evidence description contains vague language "
            "and needs clarification."
        )

    has_evidence_method = bool(
        EVIDENCE_METHOD_PATTERN.search(evidence)
    )

    if not has_evidence_method:
        return STATUS_NEEDS_CLARIFICATION, (
            "The description does not identify a recognizable "
            "measurement method, evaluation process or evidence source."
        )

    return STATUS_PRESENT, (
        "A recognizable evidence method or source has been described. "
        "Its authenticity, relevance and accuracy have not been "
        "independently verified."
    )

ASSESSMENT_FUNCTIONS = {
    "personal_ownership": assess_personal_ownership,
    "technical_depth": assess_technical_depth,
    "problem_clarity": assess_problem_clarity,
    "contribution_specificity": assess_contribution_specificity,
    "scope": assess_scope,
    "impact": assess_impact,
    "evidence_completeness": assess_evidence_completeness
}


def assess_achievement_completeness(candidate_facts):
    """
    Assess achievement information across seven dimensions.

    Parameters
    ----------
    candidate_facts : dict
        Candidate-provided information containing some or all of:
        action, technology, problem, impact, scope and evidence.

    Returns
    -------
    dict
        Structured completeness assessment.

    Raises
    ------
    TypeError
        If candidate_facts is not a dictionary.

    ValueError
        If an unsupported fact category or non-string value is supplied.
    """

    if not isinstance(candidate_facts, dict):
        raise TypeError(
            "Candidate facts must be provided as a dictionary."
        )

    invalid_categories = (
        set(candidate_facts.keys()) - VALID_FACT_CATEGORIES
    )

    if invalid_categories:
        raise ValueError(
            "Invalid fact categories: "
            + ", ".join(sorted(invalid_categories))
        )

    normalized_facts = {}

    for category, value in candidate_facts.items():

        if not isinstance(value, str):
            raise ValueError(
                f"Fact '{category}' must be a string."
            )

        normalized_facts[category] = normalize_fact(value)

    dimensions = {}

    for dimension, assessment_function in ASSESSMENT_FUNCTIONS.items():

        source_fact = DIMENSION_CONFIG[dimension]["source_fact"]

        supplied_information = normalized_facts.get(
            source_fact,
            ""
        )

        status, explanation = assessment_function(
            supplied_information
        )

        dimensions[dimension] = {
            "status": status,
            "source_fact": source_fact,
            "supplied_information": supplied_information,
            "explanation": explanation,
            "follow_up_question": (
                DIMENSION_CONFIG[dimension]["question"]
                if status != STATUS_PRESENT
                else None
            )
        }

    status_counts = {
        STATUS_PRESENT: 0,
        STATUS_NEEDS_CLARIFICATION: 0,
        STATUS_MISSING: 0
    }

    for assessment in dimensions.values():
        status_counts[assessment["status"]] += 1

    missing_dimensions = [
        dimension
        for dimension, assessment in dimensions.items()
        if assessment["status"] == STATUS_MISSING
    ]

    clarification_dimensions = [
        dimension
        for dimension, assessment in dimensions.items()
        if assessment["status"] == STATUS_NEEDS_CLARIFICATION
    ]

    complete_dimensions = [
        dimension
        for dimension, assessment in dimensions.items()
        if assessment["status"] == STATUS_PRESENT
    ]

    if status_counts[STATUS_MISSING] > 0:
        overall_status = "INCOMPLETE"

    elif status_counts[STATUS_NEEDS_CLARIFICATION] > 0:
        overall_status = "NEEDS_REVIEW"

    else:
        overall_status = "INFORMATION_COMPLETE"

    return {
        "assessment_version": "1.0",
        "overall_status": overall_status,

        "dimensions": dimensions,

        "summary": {
            "total_dimensions": len(dimensions),
            "present_count": status_counts[STATUS_PRESENT],
            "needs_clarification_count": (
                status_counts[STATUS_NEEDS_CLARIFICATION]
            ),
            "missing_count": status_counts[STATUS_MISSING]
        },

        "complete_dimensions": complete_dimensions,
        "missing_dimensions": missing_dimensions,
        "clarification_dimensions": clarification_dimensions,

        "follow_up_questions": [
            assessment["follow_up_question"]
            for assessment in dimensions.values()
            if assessment["follow_up_question"]
        ],

        "independently_verified": False,

        "accuracy_notice": (
            "This assessment evaluates the completeness and clarity "
            "of candidate-provided achievement information. "
            "It does not establish factual accuracy, verify claims "
            "or independently authenticate supporting evidence."
        )
    }