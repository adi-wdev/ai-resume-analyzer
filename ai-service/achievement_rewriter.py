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
    """
    Lowercase the first character of an ordinary sentence fragment.
    Preserve acronyms such as SQL, API and REST.
    """
    words = value.split()

    if not words:
        return value

    first_word = words[0]

    if (
        len(first_word) > 1
        and first_word.isupper()
    ):
        return value

    return value[0].lower() + value[1:]


def rewrite_achievement(candidate_facts):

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
            "independently_verified": False,
            "accuracy_notice": (
                "An achievement cannot be generated without "
                "a clear description of the candidate's contribution."
            )
        }

    # Start with the candidate's actual contribution.
    statement = cleaned_facts["action"]

    # Add technologies.
    if "technology" in cleaned_facts:

        technology = cleaned_facts["technology"]

        statement += f" using {technology}"

    # Add problem context.
    if "problem" in cleaned_facts:

        problem = normalize_fragment(
            cleaned_facts["problem"]
        )

        statement += f", focusing on {problem}"

    # Add candidate-reported impact.
    if "impact" in cleaned_facts:

        impact = normalize_fragment(
            cleaned_facts["impact"]
        )

        statement += f". Reported outcome: {impact}"

    # Add scope without inventing details.
    if "scope" in cleaned_facts:

        scope = normalize_fragment(
            cleaned_facts["scope"]
        )

        statement += f". Reported scope: {scope}"

    statement = statement.rstrip(" .") + "."

    return {
        "rewrite_status": "Draft Generated",
        "original_facts": cleaned_facts,
        "improved_statement": statement,
        "missing_information": [],
        "evidence_context": cleaned_facts.get("evidence"),
        "independently_verified": False,
        "accuracy_notice": (
            "The draft uses only candidate-provided information. "
            "Reported outcomes and scope have not been independently "
            "verified. Review all claims before using this statement "
            "in a resume."
        )
    }