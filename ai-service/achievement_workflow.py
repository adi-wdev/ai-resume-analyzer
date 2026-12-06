from achievement_fact_collector import (
    collect_achievement_facts,
    submit_achievement_facts
)

from achievement_fact_validator import (
    validate_achievement_facts
)

from achievement_rewriter import (
    rewrite_achievement
)

from achievement_evidence_analyzer import (
    analyze_achievement_evidence
)

from achievement_completeness_assessor import (
    assess_achievement_completeness
)


def run_achievement_improvement_workflow(
    original_statement,
    candidate_answers
):
    """
    Coordinates achievement fact collection, validation,
    evidence analysis, completeness assessment and rewriting.
    """

    # Step 1: Identify information needed.
    collection = collect_achievement_facts(
        original_statement
    )

    # Step 2: Process candidate answers.
    submission = submit_achievement_facts(
        original_statement,
        candidate_answers
    )

    candidate_facts = submission["candidate_facts"]

    collection["candidate_submission_status"] = (
        submission["collection_status"]
    )

    # Step 3: Validate candidate-provided information.
    if candidate_facts:

        validation = validate_achievement_facts(
            original_statement,
            candidate_facts
        )

    else:
        validation = None

    # Step 4: Analyze evidence against individual claims.
    if candidate_facts:

        evidence_analysis = analyze_achievement_evidence(
            candidate_facts
        )

    else:
        evidence_analysis = None

    # Step 5: Assess achievement information completeness.
    completeness_assessment = assess_achievement_completeness(
        candidate_facts
    )

    # Step 6: Generate an improved achievement draft.
    rewriting = rewrite_achievement(
        candidate_facts,
        evidence_analysis=evidence_analysis
    )

    rewriting["missing_facts"] = submission["missing_facts"]

    rewriting["missing_information"] = [
        question["question"]
        for question in submission["remaining_questions"]
    ]

    # Step 7: Determine overall workflow status.
    if not candidate_facts:
        workflow_status = "Awaiting Candidate Input"

    elif submission["missing_facts"]:
        workflow_status = "Additional Information Required"

    elif rewriting["rewrite_status"] == "Draft Generated":
        workflow_status = "Draft Ready for Review"

    else:
        workflow_status = "Insufficient Information"

    return {
        "workflow_status": workflow_status,

        "original_statement": original_statement,

        "fact_collection": collection,

        "fact_submission": submission,

        "fact_validation": validation,

        "evidence_analysis": evidence_analysis,

        "achievement_completeness": completeness_assessment,

        "achievement_rewriting": rewriting,

        "independently_verified": False,

        "accuracy_notice": (
            "Candidate-provided information is not independently "
            "verified. Evidence analysis evaluates textual relevance "
            "only and does not establish factual accuracy. Completeness "
            "assessment evaluates information coverage, not truthfulness. "
            "Review validation flags and supporting evidence before "
            "using the generated achievement in a resume."
        )
    }



