from achievement_fact_collector import (
    collect_achievement_facts,
    submit_achievement_facts
)

def test_basic_fact_collection():
    result = collect_achievement_facts(
        "Worked on a Java application."
    )

    assert result["original_statement"] == "Worked on a Java application."
    assert result["current_score"] == 12.0
    assert result["current_rating"] == "Needs Improvement"
    assert result["total_questions"] > 0
    assert result["collection_status"] == "Awaiting Candidate Input"


def test_required_facts_have_questions():
    result = collect_achievement_facts(
        "Worked on a Java application."
    )

    question_facts = [
        question["fact"]
        for question in result["questions"]
    ]

    assert set(result["required_facts"]) == set(question_facts)
    assert len(question_facts) == len(set(question_facts))


def test_stronger_achievement_requires_fewer_questions():
    weak_result = collect_achievement_facts(
        "Worked on a Java application."
    )

    strong_result = collect_achievement_facts(
        "Improved API response time by 40% using Java and "
        "Spring Boot, serving 1000 users, measured through "
        "performance testing."
    )

    assert (
        strong_result["total_questions"]
        < weak_result["total_questions"]
    )


def test_empty_statement():
    try:
        collect_achievement_facts("")
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_accuracy_notice():
    result = collect_achievement_facts(
        "Developed a REST API using Java."
    )

    assert "will not be invented" in result["accuracy_notice"]

def test_partial_fact_collection():
    result = submit_achievement_facts(
        "Worked on a Java application.",
        {
            "action": "Developed REST APIs",
            "technology": "Java and Spring Boot"
        }
    )

    assert result["provided_facts_count"] == 2
    assert result["required_facts_provided_count"] == 2
    assert result["remaining_questions_count"] == 4
    assert result["collection_status"] == "Partially Collected"


def test_complete_fact_collection():
    result = submit_achievement_facts(
        "Worked on a Java application.",
        {
            "action": "Developed REST APIs",
            "technology": "Java and Spring Boot",
            "problem": "Slow API response times",
            "impact": "Improved response time by 40%",
            "scope": "Used by 1000 users",
            "evidence": "Performance testing"
        }
    )

    assert result["collection_status"] == "Facts Collected"
    assert result["remaining_questions_count"] == 0
    assert result["required_facts_provided_count"] == 6


def test_empty_answers_are_not_collected():
    result = submit_achievement_facts(
        "Worked on a Java application.",
        {
            "action": "   ",
            "technology": ""
        }
    )

    assert result["provided_facts_count"] == 0
    assert result["collection_status"] == "Awaiting Candidate Input"


def test_invalid_fact_category():
    try:
        submit_achievement_facts(
            "Worked on a Java application.",
            {"salary": "10 LPA"}
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_non_string_answer():
    try:
        submit_achievement_facts(
            "Worked on a Java application.",
            {"action": 123}
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass

if __name__ == "__main__":
    test_basic_fact_collection()
    test_required_facts_have_questions()
    test_stronger_achievement_requires_fewer_questions()
    test_empty_statement()
    test_accuracy_notice()
    test_partial_fact_collection()
    test_complete_fact_collection()
    test_empty_answers_are_not_collected()
    test_invalid_fact_category()
    test_non_string_answer()

    print("\nALL ACHIEVEMENT FACT COLLECTOR TESTS PASSED!")