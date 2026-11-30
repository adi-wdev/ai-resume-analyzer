from career_scoring import calculate_career_intelligence_score


def test_complete_profile():

    profile = {
        "classified_skill_evidence": {
            "Java": [
                {"signal_strength": "practical"}
            ],
            "Python": [
                {"signal_strength": "professional"}
            ]
        },

        "professional_experience": {
            "records": [
                {
                    "job_title": "Software Engineer",
                    "company": "Google",
                    "start_date": "January 2024",
                    "responsibilities": ["Developed APIs"],
                    "achievements": ["Improved performance by 30%"],
                    "achievement_metrics": [
                        {"metrics": ["30%"]}
                    ]
                }
            ]
        },

        "projects": [
            {
                "project_name": "AI Platform",
                "description": ["Built an AI platform"],
                "technologies": ["Python", "Java"]
            }
        ],

        "education": [
            {
                "degree": "B.Tech",
                "field_of_study": "Computer Science",
                "institution": "KIIT",
                "graduation_year": 2027
            }
        ],

        "career_progression": {
            "summary": {
                "total_roles": 2,
                "total_transitions_analyzed": 1,
                "promotion_signals": 1,
                "leadership_growth_signals": 1
            }
        }
    }

    result = calculate_career_intelligence_score(profile)

    assert result["score"] is not None
    assert result["coverage"] == 100
    assert result["score"] > 0


def test_missing_experience():

    profile = {
        "classified_skill_evidence": {
            "Python": [
                {"signal_strength": "practical"}
            ]
        },
        "professional_experience": {
            "records": []
        },
        "projects": [],
        "education": [],
        "career_progression": {}
    }

    result = calculate_career_intelligence_score(profile)

    assert result["score"] is not None
    assert result["coverage"] == 30


def test_empty_profile():

    result = calculate_career_intelligence_score({})

    assert result["score"] is None
    assert result["coverage"] == 0


def test_dimension_scores():

    profile = {
        "projects": [
            {
                "project_name": "Test Project",
                "description": ["Built an application"],
                "technologies": ["Python"]
            }
        ]
    }

    result = calculate_career_intelligence_score(profile)

    assert result["dimensions"]["projects"]["score"] == 100

    assert result["dimensions"]["technical_skills"]["score"] is None

def test_score_boundaries():

    from career_scoring import clamp_score

    assert clamp_score(120) == 100
    assert clamp_score(-20) == 0
    assert clamp_score(75.456) == 75.46

def test_unknown_evidence_strength():

    profile = {
        "classified_skill_evidence": {
            "Python": [
                {"signal_strength": "unknown_level"}
            ]
        }
    }

    result = calculate_career_intelligence_score(profile)

    assert result["score"] == 10

def test_missing_dimensions():

    profile = {
        "projects": [
            {
                "project_name": "Career Platform",
                "description": ["Built an application"],
                "technologies": ["Python"]
            }
        ]
    }

    result = calculate_career_intelligence_score(profile)

    assert result["coverage"] == 20
    assert result["score"] == 100

    assert result["dimensions"]["education"]["score"] is None
    assert result["dimensions"]["professional_experience"]["score"] is None

def test_negative_evidence():

    profile = {
        "classified_skill_evidence": {
            "Java": [
                {"signal_strength": "negative"}
            ]
        }
    }

    result = calculate_career_intelligence_score(profile)

    assert result["score"] == 0



if __name__ == "__main__":

    test_complete_profile()
    test_missing_experience()
    test_empty_profile()
    test_dimension_scores()
    test_score_boundaries()
    test_unknown_evidence_strength()
    test_missing_dimensions()
    test_negative_evidence()

    print("All career scoring tests passed!")