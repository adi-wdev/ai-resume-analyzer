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

def test_completeness_assessment_is_included():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs using Spring Boot.",
            "technology": (
                "Used Java and Spring Boot to develop REST APIs "
                "with PostgreSQL."
            ),
            "problem": (
                "The existing application had slow API response times."
            ),
            "impact": "Reduced API response time by 40%.",
            "scope": "Implemented 25 REST API endpoints.",
            "evidence": (
                "Compared response times using recorded performance tests."
            )
        }
    )

    assessment = result["achievement_completeness"]

    assert assessment is not None

    assert assessment["summary"]["total_dimensions"] == 7

    assert assessment["overall_status"] == "INFORMATION_COMPLETE"


def test_completeness_assessment_identifies_missing_information():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs"
        }
    )

    assessment = result["achievement_completeness"]

    assert assessment["overall_status"] == "INCOMPLETE"

    assert assessment["summary"]["missing_count"] > 0

    assert "impact" in assessment["missing_dimensions"]


def test_completeness_assessment_runs_without_candidate_answers():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {}
    )

    assessment = result["achievement_completeness"]

    assert assessment is not None

    assert assessment["summary"]["missing_count"] == 7

    assert assessment["overall_status"] == "INCOMPLETE"


def test_completeness_assessment_generates_follow_up_questions():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs"
        }
    )

    assessment = result["achievement_completeness"]

    assert len(assessment["follow_up_questions"]) > 0


def test_completeness_assessment_does_not_claim_verification():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs",
            "impact": "Improved response time by 40%"
        }
    )

    assessment = result["achievement_completeness"]

    assert assessment["independently_verified"] is False

    assert result["independently_verified"] is False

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

    test_completeness_assessment_is_included()

    test_completeness_assessment_identifies_missing_information()

    test_completeness_assessment_runs_without_candidate_answers()

    test_completeness_assessment_generates_follow_up_questions()

    test_completeness_assessment_does_not_claim_verification()

    print("\nALL ACHIEVEMENT WORKFLOW TESTS PASSED!")

def test_evidence_analysis_is_passed_to_rewriter():

    result = run_achievement_improvement_workflow(
        "Worked on backend development",
        {
            "action": "Developed REST APIs",
            "technology": "Java and Spring Boot",
            "problem": "Slow API response times",
            "impact": "Improved response time by 40%",
            "scope": "Used by 1000 users",
            "evidence": (
                "Measured API response times before and after optimization"
            )
        }
    )

    evidence_analysis = result["evidence_analysis"]
    rewriting = result["achievement_rewriting"]

    reviews = {
        review["claim_category"]: review
        for review in rewriting["claim_evidence_reviews"]
    }

    for assessment in evidence_analysis["claim_assessments"]:

        category = assessment["claim_category"]
        review = reviews[category]

        assert review["support_status"] == assessment["support_status"]
        assert review["relevance_score"] == assessment["relevance_score"]
        assert review["human_review_required"] is True
        assert review["independently_verified"] is False

    assert rewriting["independently_verified"] is False

