from career_recommender import recommend_career_paths


def test_backend_recommendation():

    profile = {
        "skills": {
            "technical": [
                "Java",
                "Python",
                "Spring Boot",
                "PostgreSQL",
                "SQL",
                "Git"
            ]
        }
    }

    result = recommend_career_paths(profile)

    recommendations = result["recommendations"]

    assert len(recommendations) == 3

    assert recommendations[0]["career_path"] == "Backend Developer"

    assert "Java" in recommendations[0]["matched_skills"]

    assert "Docker" in recommendations[0]["missing_skills"]


def test_empty_skills():

    profile = {
        "skills": {
            "technical": []
        }
    }

    result = recommend_career_paths(profile)

    assert len(result["recommendations"]) == 0


def test_top_n():

    profile = {
        "skills": {
            "technical": [
                "Python",
                "SQL",
                "Java"
            ]
        }
    }

    result = recommend_career_paths(profile, top_n=2)

    assert len(result["recommendations"]) == 2


def test_missing_skill_identification():

    profile = {
        "skills": {
            "technical": ["Python", "SQL"]
        }
    }

    result = recommend_career_paths(profile)

    for recommendation in result["recommendations"]:

        assert "matched_skills" in recommendation
        assert "missing_skills" in recommendation
        assert "alignment_score" in recommendation


def test_invalid_top_n():

    try:
        recommend_career_paths({}, top_n=0)
        assert False, "Expected ValueError"

    except ValueError:
        pass

def test_evidence_improves_career_alignment():

    # Candidate A: Skills mentioned, but no supporting evidence.
    basic_profile = {
        "skills": {
            "technical": ["Java", "Python", "SQL"]
        },
        "classified_skill_evidence": {}
    }

    # Candidate B: Same skills with practical evidence.
    experienced_profile = {
        "skills": {
            "technical": ["Java", "Python", "SQL"]
        },
        "classified_skill_evidence": {
            "Java": [
                {"signal_strength": "professional"}
            ],
            "Python": [
                {"signal_strength": "practical"}
            ],
            "SQL": [
                {"signal_strength": "academic"}
            ]
        }
    }

    basic_result = recommend_career_paths(
        basic_profile, top_n=6
    )

    experienced_result = recommend_career_paths(
        experienced_profile, top_n=6
    )

    basic_backend = next(
        item for item in basic_result["recommendations"]
        if item["career_path"] == "Backend Developer"
    )

    experienced_backend = next(
        item for item in experienced_result["recommendations"]
        if item["career_path"] == "Backend Developer"
    )

    assert (
        experienced_backend["alignment_score"]
        > basic_backend["alignment_score"]
    )

    assert len(
        experienced_backend["evidence_supported_skills"]
    ) == 3

    print("Evidence comparison test passed!")


if __name__ == "__main__":

    test_backend_recommendation()
    test_empty_skills()
    test_top_n()
    test_missing_skill_identification()
    test_invalid_top_n()
    test_evidence_improves_career_alignment()

    print("All career recommender tests passed!")