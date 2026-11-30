from hybrid_matcher import calculate_hybrid_match


def test_perfect_match():

    result = calculate_hybrid_match(
        "Java Python Docker Linux",
        "Java Python Docker Linux"
    )

    assert result["skill_score"] == 100
    assert result["hybrid_score"] == 100
    assert result["category"] == "Excellent Match"

    print("Perfect hybrid match test passed!")


def test_partial_match():

    result = calculate_hybrid_match(
        "Java Python",
        "Java Python Docker"
    )

    assert result["skill_score"] == 66.67
    assert result["hybrid_score"] >= 0
    assert result["hybrid_score"] <= 100

    assert "Docker" in result["missing_skills"]

    print("Partial hybrid match test passed!")


def test_no_skill_match():

    result = calculate_hybrid_match(
        "Java Python",
        "Docker AWS"
    )

    assert result["skill_score"] == 0
    assert result["missing_skills"]

    print("No skill match test passed!")


def test_empty_resume():

    result = calculate_hybrid_match(
        "",
        "Java Python Docker"
    )

    assert result["skill_score"] == 0
    assert result["text_similarity_score"] == 0
    assert result["hybrid_score"] == 0

    print("Empty resume test passed!")


def test_empty_job_description():

    result = calculate_hybrid_match(
        "Java Python Docker",
        ""
    )

    assert result["skill_score"] == 0
    assert result["text_similarity_score"] == 0
    assert result["hybrid_score"] == 0

    assert result["skill_summary"]["total_required_skills"] == 0

    print("Empty job description test passed!")


def test_skill_summary():

    result = calculate_hybrid_match(
        "Java Python",
        "Java Python Docker"
    )

    summary = result["skill_summary"]

    assert summary["total_required_skills"] == 3
    assert summary["total_matched_skills"] == 2
    assert summary["total_missing_skills"] == 1

    print("Skill summary test passed!")


def test_learning_roadmap():

    result = calculate_hybrid_match(
        "Java Python Linux",
        "Java Python Docker Linux"
    )

    roadmap = result["learning_roadmap"]

    assert roadmap["total_skills_to_learn"] >= 1

    print("Learning roadmap integration test passed!")


def test_explanations():

    result = calculate_hybrid_match(
        "Java Python",
        "Java Python Docker"
    )

    assert len(result["explanations"]) >= 2

    print("Explanation test passed!")


def test_hybrid_score_calculation():

    result = calculate_hybrid_match(
        "Java Python",
        "Java Python Docker"
    )

    expected_score = round(
        result["skill_score"] * 0.7
        + result["text_similarity_score"] * 0.3,
        2
    )

    assert result["hybrid_score"] == expected_score

    print("Hybrid score calculation test passed!")


test_perfect_match()
test_partial_match()
test_no_skill_match()
test_empty_resume()
test_empty_job_description()
test_skill_summary()
test_learning_roadmap()
test_explanations()
test_hybrid_score_calculation()
