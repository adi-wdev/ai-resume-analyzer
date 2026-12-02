from achievement_workflow import (
    run_achievement_improvement_workflow
)


def test_complete_workflow():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs",
            "technology": "Java and Spring Boot",
            "problem": "Slow API response times",
            "impact": "Improved response time by 40%",
            "scope": "Used by 1000 users",
            "evidence": "Performance testing"
        }
    )

    assert result["workflow_status"] == "Draft Ready for Review"

    assert result["fact_validation"] is not None

    assert (
        result["achievement_rewriting"]["rewrite_status"]
        == "Draft Generated"
    )


def test_partial_information():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs"
        }
    )

    assert (
        result["workflow_status"]
        == "Additional Information Required"
    )

    assert (
        result["fact_collection"]["candidate_submission_status"]
        == "Partially Collected"
    )

    assert result["achievement_rewriting"]["missing_facts"] == [
        "technology",
        "impact",
        "scope",
        "evidence",
        "problem"
    ]

    assert (
        result["achievement_rewriting"]["rewrite_status"]
        == "Draft Generated"
    )

    assert len(
        result["achievement_rewriting"]["missing_information"]
    ) == 5

    assert (
        result["achievement_rewriting"]["missing_information"][0]
        == "Which programming languages, frameworks, tools or technologies did you use?"
    )


def test_no_candidate_answers():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {}
    )

    assert (
        result["workflow_status"]
        == "Awaiting Candidate Input"
    )

    assert result["fact_validation"] is None

    assert result["evidence_analysis"] is None

    assert (
        result["achievement_rewriting"]["rewrite_status"]
        == "Insufficient Information"
    )


def test_candidate_facts_are_preserved():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs",
            "technology": "Java and Spring Boot"
        }
    )

    facts = result["fact_submission"]["candidate_facts"]

    assert facts["action"] == "Developed REST APIs"

    assert facts["technology"] == "Java and Spring Boot"


def test_independent_verification_is_false():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs"
        }
    )

    assert result["independently_verified"] is False

    assert (
        result["achievement_rewriting"]["independently_verified"]
        is False
    )


def test_missing_facts_are_consistent():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs",
            "technology": "Java and Spring Boot"
        }
    )

    missing = result["fact_submission"]["missing_facts"]

    rewriting_missing = (
        result["achievement_rewriting"]["missing_facts"]
    )

    assert missing == rewriting_missing


# NEW EVIDENCE ANALYSIS TESTS


def test_evidence_analysis_is_included():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs",
            "technology": "Java and Spring Boot",
            "problem": "Slow API response times",
            "impact": "Improved response time by 40%",
            "scope": "Used by 1000 users",
            "evidence": "Measured API response times before and after optimization"
        }
    )

    evidence_analysis = result["evidence_analysis"]

    assert evidence_analysis is not None

    assert (
        evidence_analysis["analysis_status"]
        == "Completed"
    )

    assert (
        evidence_analysis["total_claims_analyzed"]
        == 5
    )

    assert len(
        evidence_analysis["claim_assessments"]
    ) == 5


def test_evidence_analysis_is_none_without_candidate_answers():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {}
    )

    assert result["evidence_analysis"] is None


def test_evidence_analysis_never_claims_independent_verification():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs",
            "impact": "Improved response time by 40%",
            "evidence": "Measured API response times before and after optimization"
        }
    )

    evidence_analysis = result["evidence_analysis"]

    assert evidence_analysis["independently_verified"] is False

    assert evidence_analysis["human_review_required"] is True

    for assessment in evidence_analysis["claim_assessments"]:

        assert assessment["independently_verified"] is False

        assert assessment["human_review_required"] is True


if __name__ == "__main__":

    test_complete_workflow()

    test_partial_information()

    test_no_candidate_answers()

    test_candidate_facts_are_preserved()

    test_independent_verification_is_false()

    test_missing_facts_are_consistent()

    test_evidence_analysis_is_included()

    test_evidence_analysis_is_none_without_candidate_answers()

    test_evidence_analysis_never_claims_independent_verification()

    print("\nALL ACHIEVEMENT WORKFLOW TESTS PASSED!")