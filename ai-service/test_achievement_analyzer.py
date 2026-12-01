from achievement_analyzer import analyze_achievement_quality


def test_quantified_achievement():

    resume = """
    Developed an application serving 500 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Quantified achievement test passed!")


def test_action_oriented_statement():

    resume = """
    Implemented REST APIs using Spring Boot.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 1

    print("Action-oriented statement test passed!")


def test_weak_statement():

    resume = """
    Responsible for backend development.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["weak_count"] == 1

    print("Weak statement test passed!")


def test_missing_metrics():

    resume = """
    Developed a backend application using Java.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["missing_metrics_count"] == 1

    print("Missing metrics test passed!")


def test_empty_resume():

    result = analyze_achievement_quality("")

    assert result["total_statements_analyzed"] == 0

    print("Empty resume test passed!")


def test_mixed_achievements():

    resume = """
    Developed 20 REST API endpoints.
    Responsible for database management.
    Optimized application performance by 35%.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 2
    assert result["quality_summary"]["weak_count"] == 1
    assert result["quality_summary"]["action_oriented_count"] == 2

    print("Mixed achievements test passed!")


def test_duplicate_statements():

    resume = """
    Developed 10 API endpoints.
    Developed 10 API endpoints.
    developed   10 API endpoints.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    assert result["total_statements_analyzed"] == 1

    print("Duplicate achievement detection test passed!")

def test_year_is_not_a_metric():
    resume = """
    Developed Java projects in 2025.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 1
    assert result["quality_summary"]["quantified_count"] == 0
    assert result["quality_summary"]["missing_metrics_count"] == 1

    print("Year false positive test passed!")


def test_unrecognized_numeric_unit():
    resume = """
    Managed 5 modules.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 1
    assert result["quality_summary"]["quantified_count"] == 0

    print("Unrecognized numeric unit test passed!")


def test_action_verb_substring_false_positive():
    resume = """
    Management of project resources and documentation.
    """

    result = analyze_achievement_quality(resume)

    assert result["total_statements_analyzed"] == 0
    assert result["quality_summary"]["action_oriented_count"] == 0

    print("Action verb substring false positive test passed!")

def test_decimal_percentage():
    resume = """
    Improved application performance by 35.5%.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Decimal percentage test passed!")


def test_large_user_count():
    resume = """
    Built a platform serving 1200 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Large user count test passed!")


def test_metric_case_insensitivity():
    resume = """
    Managed 50 USERS across multiple applications.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Metric case insensitivity test passed!")


def test_number_without_metric_unit():
    resume = """
    Developed 5 modules during college.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 1
    assert result["quality_summary"]["quantified_count"] == 0

    print("Number without metric unit test passed!")

def test_strong_achievement_classification():
    resume = """
    Improved API performance by 35%.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["strong_count"] == 1
    assert result["quality_summary"]["moderate_count"] == 0

    print("Strong achievement classification test passed!")


def test_moderate_achievement_classification():
    resume = """
    Developed a REST API using Spring Boot.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["moderate_count"] == 1
    assert result["quality_summary"]["strong_count"] == 0

    print("Moderate achievement classification test passed!")


def test_weak_achievement_classification():
    resume = """
    Responsible for backend development.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["weak_count"] == 1
    assert result["quality_summary"]["strong_count"] == 0
    assert result["quality_summary"]["moderate_count"] == 0

    print("Weak achievement classification test passed!")

def test_weak_statement_with_metric():
    resume = """
    Responsible for managing 50 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["weak_count"] == 1
    assert result["quality_summary"]["quantified_count"] == 0
    assert result["quality_summary"]["strong_count"] == 0

    print("Weak statement with metric test passed!")

def test_developing_action_verb():
    resume = """
    Developing scalable applications for enterprise clients.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 1

    print("Developing action verb test passed!")


def test_implements_action_verb():
    resume = """
    Implements REST APIs using Spring Boot.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 1

    print("Implements action verb test passed!")


def test_building_action_verb():
    resume = """
    Building automated testing pipelines.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 1

    print("Building action verb test passed!")

def test_currency_metric():
    resume = """
    Generated ₹5 lakh in revenue.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Currency metric test passed!")


def test_database_query_metric():
    resume = """
    Reduced database queries by 40%.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Database query metric test passed!")


def test_transaction_metric():
    resume = """
    Processed 10000 transactions.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Transaction metric test passed!")


def test_download_metric():
    resume = """
    Increased downloads by 2000.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["quantified_count"] == 1

    print("Download metric test passed!")

def test_ignore_skills_section():
    resume = """
    Skills
    Developed applications using Java.
    Managed 50 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["total_statements_analyzed"] == 0
    print("Skills section filtering test passed!")


def test_analyze_experience_and_projects_sections():
    resume = """
    Experience
    Developed REST APIs using Spring Boot.

    Projects
    Improved application performance by 35%.

    Skills
    Managed 50 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 2
    assert result["quality_summary"]["quantified_count"] == 1

    print("Experience and projects section test passed!")


def test_analyze_unstructured_resume():
    resume = """
    Developed REST APIs using Java.
    Improved application performance by 35%.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["action_oriented_count"] == 2
    assert result["quality_summary"]["quantified_count"] == 1

    print("Unstructured resume compatibility test passed!")

def test_responsibility_classification():
    resume = """
    Experience
    Managed database operations.
    """

    result = analyze_achievement_quality(resume)

    assert result["total_statements_analyzed"] == 1
    assert result["quality_summary"]["moderate_count"] == 1

    print("Responsibility classification test passed!")


def test_task_classification():
    resume = """
    Projects
    Developed REST APIs using Spring Boot.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["moderate_count"] == 1

    print("Task classification test passed!")


def test_measurable_accomplishment_classification():
    resume = """
    Experience
    Reduced API response time by 40%.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["strong_count"] == 1

    print("Measurable accomplishment test passed!")


def test_multiple_accomplishments():
    resume = """
    Experience
    Increased application performance by 35%.
    Projects
    Built a platform serving 500 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["quality_summary"]["strong_count"] == 2

    print("Multiple accomplishments test passed!")

def test_responsibility_type_detection():
    resume = """
    Experience
    Managed database operations.
    """

    result = analyze_achievement_quality(resume)

    assert result["responsibility_count"] == 1
    print("Responsibility type detection test passed!")


def test_task_type_detection():
    resume = """
    Projects
    Developed REST APIs using Spring Boot.
    """

    result = analyze_achievement_quality(resume)

    assert result["task_count"] == 1
    print("Task type detection test passed!")


def test_accomplishment_type_detection():
    resume = """
    Experience
    Reduced API response time by 40%.
    """

    result = analyze_achievement_quality(resume)

    assert result["accomplishment_count"] == 1
    print("Accomplishment type detection test passed!")


def test_high_impact_accomplishment_detection():
    resume = """
    Experience
    Reduced API response time by 40%, improving performance for 10000 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["high_impact_count"] == 1
    print("High-impact accomplishment test passed!")

def test_year_should_not_count_as_impact_metric():
    resume = """
    Experience
    Reduced API response time by 40% in 2025.
    """

    result = analyze_achievement_quality(resume)

    assert result["high_impact_count"] == 0
    assert result["accomplishment_count"] == 1
    print("Year exclusion test passed!")


def test_percentage_and_user_count_indicate_high_impact():
    resume = """
    Experience
    Improved performance by 40%, serving 10000 users.
    """

    result = analyze_achievement_quality(resume)

    assert result["high_impact_count"] == 1
    print("Multiple impact indicators test passed!")


def test_two_dates_should_not_indicate_high_impact():
    resume = """
    Experience
    Managed operations from 2022 to 2025.
    """

    result = analyze_achievement_quality(resume)

    assert result["high_impact_count"] == 0
    print("Date exclusion test passed!")


def test_currency_and_percentage_indicate_high_impact():
    resume = """
    Achievements
    Generated ₹5 lakh in revenue and increased sales by 30%.
    """

    result = analyze_achievement_quality(resume)

    assert result["high_impact_count"] == 1
    print("Currency and percentage impact test passed!")

def test_analyzed_statements_are_returned():

    resume_text = """
    EXPERIENCE

    Developed REST APIs using Java.
    Improved API performance by 35%.
    """

    result = analyze_achievement_quality(resume_text)

    assert "analyzed_statements" in result

    assert isinstance(
        result["analyzed_statements"],
        list
    )

    assert len(result["analyzed_statements"]) > 0

    assert (
        result["total_statements_analyzed"]
        == len(result["analyzed_statements"])
    )


def test_empty_resume_returns_empty_analyzed_statements():

    result = analyze_achievement_quality("")

    assert result["analyzed_statements"] == []
    assert result["total_statements_analyzed"] == 0

if __name__ == "__main__":

    test_quantified_achievement()
    test_action_oriented_statement()
    test_weak_statement()
    test_missing_metrics()
    test_empty_resume()
    test_mixed_achievements()
    test_duplicate_statements()
    test_year_is_not_a_metric()
    test_unrecognized_numeric_unit()
    test_action_verb_substring_false_positive()
    test_decimal_percentage()
    test_large_user_count()
    test_metric_case_insensitivity()
    test_number_without_metric_unit()
    test_strong_achievement_classification()
    test_moderate_achievement_classification()
    test_weak_achievement_classification()
    test_weak_statement_with_metric()
    test_developing_action_verb()
    test_implements_action_verb()
    test_building_action_verb()
    test_currency_metric()
    test_database_query_metric()
    test_transaction_metric()
    test_download_metric()
    test_ignore_skills_section()
    test_analyze_experience_and_projects_sections()
    test_analyze_unstructured_resume()
    test_responsibility_classification()
    test_task_classification()
    test_measurable_accomplishment_classification()
    test_multiple_accomplishments()
    test_responsibility_type_detection()
    test_task_type_detection()
    test_accomplishment_type_detection()
    test_high_impact_accomplishment_detection()
    test_year_should_not_count_as_impact_metric()
    test_percentage_and_user_count_indicate_high_impact()
    test_two_dates_should_not_indicate_high_impact()
    test_currency_and_percentage_indicate_high_impact()
    test_analyzed_statements_are_returned()
    test_empty_resume_returns_empty_analyzed_statements()
