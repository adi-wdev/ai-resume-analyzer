from job_matcher import calculate_match, analyze_job_description


def test_perfect_match():

    result = calculate_match(
        "Java Python Docker",
        "Java Python Docker"
    )

    assert result["match_score"] == 100
    assert len(result["missing_skills"]) == 0
    assert result["category"] == "Excellent Match"

    print("Perfect match test passed!")


def test_partial_match():

    result = calculate_match(
        "Java Python",
        "Java Python Docker"
    )

    assert result["match_score"] == 66.67
    assert "Docker" in result["missing_skills"]
    assert result["category"] == "Good Match"

    print("Partial match test passed!")


def test_no_match():

    result = calculate_match(
        "Java Python",
        "Docker AWS"
    )

    assert result["match_score"] == 0
    assert len(result["matched_skills"]) == 0
    assert len(result["missing_skills"]) == 2

    print("No match test passed!")


def test_empty_resume():

    result = calculate_match(
        "",
        "Java Python"
    )

    assert result["match_score"] == 0
    assert len(result["resume_skills"]) == 0

    print("Empty resume test passed!")


def test_empty_job_description():

    result = calculate_match(
        "Java Python",
        ""
    )

    assert result["match_score"] == 0
    assert len(result["required_skills"]) == 0
    assert "No recognizable skills" in result["recommendation"]

    print("Empty job description test passed!")


def test_duplicate_skills():

    result = calculate_match(
        "Java Java Python Python",
        "Java Java Python Docker Docker"
    )

    assert result["match_score"] == 66.67
    assert result["resume_skills"].count("Java") == 1
    assert result["required_skills"].count("Docker") == 1

    print("Duplicate skills test passed!")


def test_unknown_skills():

    result = calculate_match(
        "I enjoy reading books.",
        "I need someone who enjoys travelling."
    )

    assert result["match_score"] == 0
    assert result["required_skills"] == []

    print("Unknown skills test passed!")


def test_job_description_analysis():

    result = analyze_job_description(
        "Java Python Docker"
    )

    assert result["total_required_skills"] == 3
    assert "Java" in result["required_skills"]

    print("Job description analysis test passed!")


test_perfect_match()
test_partial_match()
test_no_match()
test_empty_resume()
test_empty_job_description()
test_duplicate_skills()
test_unknown_skills()
test_job_description_analysis()