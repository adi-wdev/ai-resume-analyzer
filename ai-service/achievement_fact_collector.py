from achievement_improver import analyze_achievement_for_improvement


FACT_QUESTIONS = {
    "action": {
        "label": "Personal Contribution",
        "question": "What exactly did you personally do?"
    },
    "technology": {
        "label": "Technologies Used",
        "question": "Which programming languages, frameworks, tools or technologies did you use?"
    },
    "problem": {
        "label": "Problem Solved",
        "question": "What problem or challenge were you trying to solve?"
    },
    "impact": {
        "label": "Measurable Impact",
        "question": "What measurable result did your work achieve, if any?"
    },
    "scope": {
        "label": "Project Scope",
        "question": "How many users, applications, APIs, transactions or team members were involved, if known?"
    },
    "evidence": {
        "label": "Supporting Evidence",
        "question": "How was the result measured or evaluated?"
    }
}


def collect_achievement_facts(statement):
    if not isinstance(statement, str) or not statement.strip():
        raise ValueError("Achievement statement cannot be empty.")

    analysis = analyze_achievement_for_improvement(statement)

    improvement_dimensions = {
        item["dimension"]
        for item in analysis["improvement_details"]
    }

    dimension_to_fact = {
        "action_strength": "action",
        "specificity": "technology",
        "measurable_impact": "impact",
        "scope": "scope",
        "evidence_quality": "evidence",
        "business_impact": "problem"
    }

    required_facts = []

    for dimension, fact_key in dimension_to_fact.items():
        if dimension in improvement_dimensions:
            required_facts.append(fact_key)

    questions = [
        {
            "fact": fact,
            "label": FACT_QUESTIONS[fact]["label"],
            "question": FACT_QUESTIONS[fact]["question"]
        }
        for fact in required_facts
    ]

    return {
        "original_statement": statement.strip(),
        "current_score": analysis["current_score"],
        "current_rating": analysis["current_rating"],
        "required_facts": required_facts,
        "questions": questions,
        "total_questions": len(questions),
        "collection_status": (
            "Awaiting Candidate Input" if questions
            else "No Additional Facts Required"
        ),
        "accuracy_notice": (
            "Only information explicitly provided by the candidate "
            "will be used. Missing facts will not be invented."
        )
    }

def submit_achievement_facts(statement, candidate_answers):

    if not isinstance(candidate_answers, dict):
        raise ValueError("Candidate answers must be a dictionary.")

    collection = collect_achievement_facts(statement)

    valid_facts = set(FACT_QUESTIONS.keys())

    invalid_facts = set(candidate_answers.keys()) - valid_facts

    if invalid_facts:
        raise ValueError(
            f"Invalid fact categories: {sorted(invalid_facts)}"
        )

    collected_facts = {}

    for fact, answer in candidate_answers.items():

        if not isinstance(answer, str):
            raise ValueError(
                f"Answer for '{fact}' must be a string."
            )

        if answer.strip():
            collected_facts[fact] = answer.strip()

    missing_facts = [
        fact
        for fact in collection["required_facts"]
        if fact not in collected_facts
    ]

    remaining_questions = [
        question
        for question in collection["questions"]
        if question["fact"] in missing_facts
    ]

    required_facts_provided = sum(
        1 for fact in collection["required_facts"]
        if fact in collected_facts
    )

    if not collection["required_facts"]:
        status = "No Additional Facts Required"
    elif not missing_facts:
        status = "Facts Collected"
    elif required_facts_provided > 0:
        status = "Partially Collected"
    else:
        status = "Awaiting Candidate Input"

    return {
        "original_statement": statement.strip(),
        "candidate_facts": collected_facts,
        "provided_facts_count": len(collected_facts),
        "required_facts_count": len(collection["required_facts"]),
        "required_facts_provided_count": required_facts_provided,
        "missing_facts": missing_facts,
        "remaining_questions": remaining_questions,
        "remaining_questions_count": len(remaining_questions),
        "collection_status": status,
        "accuracy_notice": (
            "Only candidate-provided information is stored. "
            "Missing information has not been assumed or invented."
        )
    }