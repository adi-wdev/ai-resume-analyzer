from achievement_scorer import score_achievement


def test_empty_statement():
    result = score_achievement("")

    assert result["score"] == 0
    assert result["rating"] == "Not Analyzed"


def test_quantified_achievement_scores_higher():
    basic = score_achievement(
        "Developed REST APIs using Spring Boot."
    )

    quantified = score_achievement(
        "Improved API performance by 40%."
    )

    assert quantified["score"] > basic["score"]


def test_scope_increases_score():
    basic = score_achievement(
        "Improved application performance by 30%."
    )

    large_scope = score_achievement(
        "Improved application performance by 30%, "
        "serving 10000 users."
    )

    assert large_scope["dimensions"]["scope"] > basic["dimensions"]["scope"]


def test_business_impact_detection():
    result = score_achievement(
        "Generated ₹5 lakh in revenue."
    )

    assert result["dimensions"]["business_impact"] > 0


def test_score_is_within_valid_range():
    result = score_achievement(
        "Developed and deployed a platform serving "
        "10000 users, reducing operating costs by 25%."
    )

    assert 0 <= result["score"] <= 100


def test_explanations_are_provided():
    result = score_achievement(
        "Reduced API response time by 40%."
    )

    assert len(result["explanations"]) > 0


def test_all_scoring_dimensions_exist():
    result = score_achievement(
        "Developed REST APIs using Java."
    )

    expected_dimensions = [
        "action_strength",
        "measurable_impact",
        "specificity",
        "scope",
        "business_impact",
        "evidence_quality"
    ]

    for dimension in expected_dimensions:
        assert dimension in result["dimensions"]

def test_percentage_is_recognized_as_impact():
    result = score_achievement(
        "Improved API performance by 40%."
    )

    assert result["dimensions"]["measurable_impact"] == 100


def test_year_is_not_measurable_impact():
    result = score_achievement(
        "Developed applications using Java in 2025."
    )

    assert result["dimensions"]["measurable_impact"] == 0


def test_number_without_unit_is_not_impact():
    result = score_achievement(
        "Developed 5 applications using Java."
    )

    assert result["dimensions"]["measurable_impact"] == 0


def test_weak_phrase_reduces_action_strength():
    result = score_achievement(
        "Worked on improving API performance by 40%."
    )

    assert result["dimensions"]["action_strength"] < 100


def test_business_impact_requires_relevant_context():
    result = score_achievement(
        "Developed a business application using Java."
    )

    assert result["dimensions"]["business_impact"] == 0


def test_currency_is_measurable_impact():
    result = score_achievement(
        "Generated ₹5 lakh in revenue."
    )

    assert result["dimensions"]["measurable_impact"] == 100


def test_scope_and_impact_are_separate():
    result = score_achievement(
        "Developed an application serving 10000 users."
    )

    assert result["dimensions"]["scope"] == 100
    assert result["dimensions"]["measurable_impact"] == 0

def test_realistic_achievement_examples():
    examples = [
        "Developed a REST API using Java and Spring Boot.",
        "Improved API response time by 40%.",
        "Reduced operational costs by ₹5 lakh.",
        "Worked on a business application.",
        "Built a platform serving 10000 users."
    ]

    for statement in examples:
        result = score_achievement(statement)

        print("\nStatement:", statement)
        print("Score:", result["score"])
        print("Rating:", result["rating"])
        print("Dimensions:", result["dimensions"])

def test_explicit_evidence_gets_high_score():
    result = score_achievement(
        "Improved performance by 40%, measured using load testing."
    )
    assert result["dimensions"]["evidence_quality"] == 100


def test_quantified_claim_without_evidence_gets_partial_score():
    result = score_achievement(
        "Improved performance by 40%."
    )
    assert result["dimensions"]["evidence_quality"] == 70


def test_evidence_indicator_without_metric_is_not_enough():
    result = score_achievement(
        "Improved performance, measured using load testing."
    )
    assert result["dimensions"]["evidence_quality"] == 40

def test_personal_estimate_is_not_trusted_as_evidence():
    result = score_achievement(
        "Improved performance by 40%, according to my personal estimate."
    )
    assert result["dimensions"]["evidence_quality"] == 20


def test_testing_phrase_without_achievement_is_not_enough():
    result = score_achievement(
        "Worked on an API, measured using load testing."
    )
    assert result["dimensions"]["evidence_quality"] == 0


def test_unverified_result_gets_low_evidence_score():
    result = score_achievement(
        "Improved performance by 40%, but the result was not verified."
    )
    assert result["dimensions"]["evidence_quality"] == 20

def test_unverified_claim_retains_measurable_impact():
    result = score_achievement(
        "Improved performance by 40%, but the result was not verified."
    )

    assert result["dimensions"]["measurable_impact"] == 100
    assert result["dimensions"]["evidence_quality"] == 20

def test_user_count_is_scope_not_impact():
    result = score_achievement(
        "Built a platform serving 10000 users."
    )

    assert result["dimensions"]["scope"] == 100
    assert result["dimensions"]["measurable_impact"] == 0


def test_percentage_improvement_is_measurable_impact():
    result = score_achievement(
        "Improved API performance by 40%."
    )

    assert result["dimensions"]["measurable_impact"] == 100


def test_scope_and_percentage_impact_can_coexist():
    result = score_achievement(
        "Increased active users by 30% across 10000 users."
    )

    assert result["dimensions"]["measurable_impact"] == 100
    assert result["dimensions"]["scope"] == 100

def test_generated_revenue_is_measurable_impact():
    result = score_achievement(
        "Generated ₹5 lakh in revenue."
    )

    assert result["dimensions"]["measurable_impact"] == 100


def test_reduced_costs_is_measurable_impact():
    result = score_achievement(
        "Reduced operational costs by ₹5 lakh."
    )

    assert result["dimensions"]["measurable_impact"] == 100


def test_managed_budget_is_not_automatically_impact():
    result = score_achievement(
        "Managed a project budget of ₹5 lakh."
    )

    assert result["dimensions"]["measurable_impact"] == 0

def test_financial_responsibility_does_not_hide_other_impact():
    result = score_achievement(
        "Managed a project budget of ₹5 lakh while improving API performance by 20%."
    )

    assert result["dimensions"]["measurable_impact"] == 100

def test_unrelated_reduction_does_not_validate_managed_budget():
    result = score_achievement(
        "Managed a project budget of ₹5 lakh and reduced manual work."
    )

    assert result["dimensions"]["measurable_impact"] == 0

def test_action_verb_present_participle():
    result = score_achievement(
        "Improving API performance by 30%."
    )

    assert result["dimensions"]["action_strength"] == 100


def test_action_verb_base_form():
    result = score_achievement(
        "Develop an application using Java."
    )

    assert result["dimensions"]["action_strength"] == 100


def test_action_verb_past_participle():
    result = score_achievement(
        "Automated the deployment process."
    )

    assert result["dimensions"]["action_strength"] == 100

def test_specificity_detects_complete_words():
    result = score_achievement(
        "Developed an API using Java."
    )

    assert result["dimensions"]["specificity"] == 60


def test_specificity_detects_multiple_terms():
    result = score_achievement(
        "Improved API response time."
    )

    assert result["dimensions"]["specificity"] == 100


def test_specificity_ignores_substring_matches():
    result = score_achievement(
        "Created a happy application."
    )

    assert result["dimensions"]["specificity"] == 60

def test_specificity_recognizes_plural_costs():
    result = score_achievement(
        "Reduced operational costs by ₹5 lakh."
    )

    assert result["dimensions"]["specificity"] == 60


def test_specificity_recognizes_plural_services():
    result = score_achievement(
        "Developed services for multiple applications."
    )

    assert result["dimensions"]["specificity"] == 100


def test_business_impact_detects_revenue():
    result = score_achievement(
        "Generated revenue of ₹5 lakh."
    )

    assert result["dimensions"]["business_impact"] == 100


def test_business_impact_detects_cost_savings():
    result = score_achievement(
        "Reduced operational costs by 20%."
    )

    assert result["dimensions"]["business_impact"] == 100


def test_business_impact_ignores_substring_matches():
    result = score_achievement(
        "Developed a Salesforce integration."
    )

    assert result["dimensions"]["business_impact"] == 0

if __name__ == "__main__":
    test_empty_statement()
    test_quantified_achievement_scores_higher()
    test_scope_increases_score()
    test_business_impact_detection()
    test_score_is_within_valid_range()
    test_explanations_are_provided()
    test_all_scoring_dimensions_exist()

    test_percentage_is_recognized_as_impact()
    test_year_is_not_measurable_impact()
    test_number_without_unit_is_not_impact()
    test_weak_phrase_reduces_action_strength()
    test_business_impact_requires_relevant_context()
    test_currency_is_measurable_impact()
    test_scope_and_impact_are_separate()
    test_realistic_achievement_examples()

    test_explicit_evidence_gets_high_score()
    test_quantified_claim_without_evidence_gets_partial_score()
    test_evidence_indicator_without_metric_is_not_enough()
    test_personal_estimate_is_not_trusted_as_evidence()
    test_testing_phrase_without_achievement_is_not_enough()
    test_unverified_result_gets_low_evidence_score()
    test_unverified_claim_retains_measurable_impact()
    test_user_count_is_scope_not_impact()
    test_percentage_improvement_is_measurable_impact()
    test_scope_and_percentage_impact_can_coexist()
    test_generated_revenue_is_measurable_impact()
    test_reduced_costs_is_measurable_impact()
    test_managed_budget_is_not_automatically_impact()
    test_financial_responsibility_does_not_hide_other_impact()
    test_unrelated_reduction_does_not_validate_managed_budget()
    test_action_verb_present_participle()
    test_action_verb_base_form()
    test_action_verb_past_participle()
    test_specificity_detects_complete_words()
    test_specificity_detects_multiple_terms()
    test_specificity_ignores_substring_matches()
    test_specificity_recognizes_plural_costs()
    test_specificity_recognizes_plural_services()
    test_business_impact_detects_revenue()
    test_business_impact_detects_cost_savings()
    test_business_impact_ignores_substring_matches()
    print("All achievement scorer tests passed!")