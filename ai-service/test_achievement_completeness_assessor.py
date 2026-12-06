import pytest

from achievement_completeness_assessor import (
    assess_achievement_completeness,
    STATUS_PRESENT,
    STATUS_NEEDS_CLARIFICATION,
    STATUS_MISSING
)


def test_complete_achievement_information():

    facts = {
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

    result = assess_achievement_completeness(facts)

    assert result["overall_status"] == "INFORMATION_COMPLETE"

    assert result["summary"]["present_count"] == 7

    assert result["summary"]["missing_count"] == 0

    assert result["summary"]["needs_clarification_count"] == 0


def test_empty_candidate_facts():

    result = assess_achievement_completeness({})

    assert result["overall_status"] == "INCOMPLETE"

    assert result["summary"]["missing_count"] == 7

    assert result["summary"]["present_count"] == 0

    assert result["summary"]["needs_clarification_count"] == 0


def test_missing_impact():

    facts = {
        "action": "Developed REST APIs using Spring Boot.",
        "technology": "Java, Spring Boot and PostgreSQL.",
        "problem": "The application had slow response times.",
        "scope": "Implemented 20 API endpoints.",
        "evidence": "Evaluated performance using recorded API tests."
    }

    result = assess_achievement_completeness(facts)

    assert result["dimensions"]["impact"]["status"] == STATUS_MISSING

    assert "impact" in result["missing_dimensions"]

    assert result["overall_status"] == "INCOMPLETE"


def test_vague_personal_ownership():

    facts = {
        "action": "Worked on backend development."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["personal_ownership"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_specific_personal_contribution():

    facts = {
        "action": (
            "Implemented authentication and authorization "
            "for backend REST APIs."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["personal_ownership"]["status"]
        == STATUS_PRESENT
    )

    assert (
        result["dimensions"]["contribution_specificity"]["status"]
        == STATUS_PRESENT
    )


def test_generic_technology_requires_clarification():

    facts = {
        "technology": "Programming"
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["technical_depth"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_technology_list_requires_application_context():

    facts = {
        "technology": "Java, Spring Boot, PostgreSQL and REST APIs."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["technical_depth"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_practical_technology_application():

    facts = {
        "technology": (
            "Used Java and Spring Boot to build REST APIs "
            "with PostgreSQL."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["technical_depth"]["status"]
        == STATUS_PRESENT
    )


def test_technical_implementation_details():

    facts = {
        "technology": (
            "Optimized PostgreSQL queries and implemented "
            "database indexing."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["technical_depth"]["status"]
        == STATUS_PRESENT
    )


def test_technology_familiarity_is_not_practical_application():

    facts = {
        "technology": "Familiar with Java and Spring Boot."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["technical_depth"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )

def test_vague_problem_description():

    facts = {
        "problem": "Some improvements were needed."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["problem_clarity"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_problem_description_too_short():

    facts = {
        "problem": "Slow application."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["problem_clarity"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_scope_without_quantity():

    facts = {
        "scope": "Worked across multiple applications."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_quantified_scope():

    facts = {
        "scope": "Implemented 25 API endpoints."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_PRESENT
    )


def test_qualitative_impact_needs_clarification():

    facts = {
        "impact": "Improved application performance."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_quantified_impact():

    facts = {
        "impact": "Reduced response time by 40%."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_PRESENT
    )


def test_generic_evidence_requires_clarification():

    facts = {
        "evidence": "Testing"
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["evidence_completeness"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_detailed_evidence_description():

    facts = {
        "evidence": (
            "Compared application response times using "
            "recorded performance testing results."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["evidence_completeness"]["status"]
        == STATUS_PRESENT
    )


def test_follow_up_questions_are_generated():

    result = assess_achievement_completeness({})

    assert len(result["follow_up_questions"]) == 7

    assert all(
        isinstance(question, str)
        for question in result["follow_up_questions"]
    )


def test_present_dimensions_do_not_generate_questions():

    facts = {
        "action": "Developed backend REST APIs using Java."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["personal_ownership"]["follow_up_question"]
        is None
    )


def test_independent_verification_is_false():

    facts = {
        "action": "Developed REST APIs using Spring Boot."
    }

    result = assess_achievement_completeness(facts)

    assert result["independently_verified"] is False


def test_invalid_input_type():

    with pytest.raises(TypeError):
        assess_achievement_completeness("invalid input")


def test_invalid_fact_category():

    with pytest.raises(ValueError):
        assess_achievement_completeness({
            "salary": "50000"
        })


def test_non_string_fact():

    with pytest.raises(ValueError):
        assess_achievement_completeness({
            "action": 123
        })


def test_whitespace_is_normalized():

    facts = {
        "action": "  Developed   backend   REST APIs.  "
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["personal_ownership"]["supplied_information"]
        == "Developed backend REST APIs."
    )


def test_assessment_has_all_seven_dimensions():

    result = assess_achievement_completeness({})

    expected_dimensions = {
        "personal_ownership",
        "technical_depth",
        "problem_clarity",
        "contribution_specificity",
        "scope",
        "impact",
        "evidence_completeness"
    }

    assert set(result["dimensions"].keys()) == expected_dimensions

    assert result["summary"]["total_dimensions"] == 7

def test_scope_number_is_not_automatically_impact():

    facts = {
        "impact": "Worked with 500 users."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_project_count_is_not_automatically_impact():

    facts = {
        "impact": "Managed 3 projects."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_quantified_performance_improvement_is_impact():

    facts = {
        "impact": "Improved API performance by 40%."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_PRESENT
    )


def test_reduced_deployment_time_is_impact():

    facts = {
        "impact": "Reduced deployment time by 2 hours."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_PRESENT
    )


def test_generic_testing_is_not_complete_evidence():

    facts = {
        "evidence": "Performed testing and analysis."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["evidence_completeness"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_recorded_benchmark_results_are_evidence():

    facts = {
        "evidence": "Compared response times using recorded benchmark results."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["evidence_completeness"]["status"]
        == STATUS_PRESENT
    )


def test_application_logs_are_recognized_as_evidence():

    facts = {
        "evidence": "Reviewed application logs and monitoring reports."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["evidence_completeness"]["status"]
        == STATUS_PRESENT
    )

def test_general_development_activity_needs_clarification():

    facts = {
        "action": (
            "Developed backend applications "
            "using Java and Spring Boot."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["contribution_specificity"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_authentication_implementation_is_specific():

    facts = {
        "action": (
            "Implemented JWT authentication and "
            "role-based authorization for backend APIs."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["contribution_specificity"]["status"]
        == STATUS_PRESENT
    )


def test_database_optimization_is_specific():

    facts = {
        "action": (
            "Optimized PostgreSQL queries and "
            "implemented database indexing."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["contribution_specificity"]["status"]
        == STATUS_PRESENT
    )


def test_general_api_development_is_specific():

    facts = {
        "action": (
            "Developed REST APIs using Spring Boot."
        )
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["contribution_specificity"]["status"]
        == STATUS_PRESENT
    )

def test_year_alone_is_not_quantified_scope():

    facts = {
        "scope": "Developed applications in 2025."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_api_endpoint_count_is_quantified_scope():

    facts = {
        "scope": "Implemented 25 API endpoints."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_PRESENT
    )


def test_user_count_is_quantified_scope():

    facts = {
        "scope": "Developed a platform serving 500 users."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_PRESENT
    )


def test_project_count_is_quantified_scope():

    facts = {
        "scope": "Managed 3 projects."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_PRESENT
    )


def test_number_without_scope_unit_needs_clarification():

    facts = {
        "scope": "Worked on the project for 2025."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_NEEDS_CLARIFICATION
    )


def test_team_member_count_is_quantified_scope():

    facts = {
        "scope": "Collaborated with 6 team members."
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["scope"]["status"]
        == STATUS_PRESENT
    )

def test_faster_response_time_is_recognized_as_impact():
    facts = {
        "impact": "40% faster response time"
    }

    result = assess_achievement_completeness(facts)

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_PRESENT
    )

@pytest.mark.parametrize(
    "impact",
    [
        "Generated ₹50,000 in additional revenue.",
        "Saved $2,500 in operational costs.",
        "Generated €1,200 in monthly revenue.",
        "Reduced costs by £500."
    ]
)
def test_currency_based_impact_is_recognized(impact):

    result = assess_achievement_completeness({
        "impact": impact
    })

    assert (
        result["dimensions"]["impact"]["status"]
        == STATUS_PRESENT
    )