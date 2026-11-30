from score_explainer import explain_career_intelligence


def test_complete_explanation():

    profile = {
        "career_intelligence": {
            "score": 80,
            "category": "Strong profile evidence",
            "coverage": 100,
            "dimensions": {
                "technical_skills": {"score": 90},
                "professional_experience": {"score": 80},
                "projects": {"score": 100},
                "achievements": {"score": 70},
                "education": {"score": 90},
                "career_progression": {"score": 60}
            }
        },

        "classified_skill_evidence": {
            "Java": [
                {"signal_strength": "professional"}
            ],
            "Python": [
                {"signal_strength": "practical"}
            ]
        },

        "professional_experience": {
            "records": [
                {
                    "job_title": "Software Engineer",
                    "company": "Google",
                    "responsibilities": ["Developed APIs"],
                    "achievements": ["Improved performance"],
                    "achievement_metrics": [
                        {"metrics": ["30%"]}
                    ]
                }
            ]
        },

        "projects": [
            {
                "project_name": "AI Platform",
                "technologies": ["Python", "Java"]
            }
        ],

        "education": [
            {"degree": "B.Tech"}
        ],

        "career_progression": {
            "summary": {
                "total_roles": 2,
                "promotion_signals": 1,
                "leadership_growth_signals": 1
            }
        }
    }

    result = explain_career_intelligence(profile)

    assert result["overall_score"] == 80

    assert result["assessed_dimensions"] == 6

    assert "technical_skills" in result["dimension_explanations"]

    assert result["dimension_explanations"]["technical_skills"]["score"] == 90


def test_missing_information():

    profile = {
        "career_intelligence": {
            "score": 50,
            "category": "Developing profile evidence",
            "coverage": 30,
            "dimensions": {
                "technical_skills": {"score": 50},
                "professional_experience": {"score": None},
                "projects": {"score": None},
                "achievements": {"score": None},
                "education": {"score": None},
                "career_progression": {"score": None}
            }
        }
    }

    result = explain_career_intelligence(profile)

    assert result["assessed_dimensions"] == 1

    assert result["dimension_explanations"][
        "professional_experience"
    ]["status"] == "Not assessed"


def test_empty_profile():

    result = explain_career_intelligence({})

    assert result["overall_score"] is None

    assert result["assessed_dimensions"] == 0

    assert len(result["limitations"]) > 0


if __name__ == "__main__":

    test_complete_explanation()
    test_missing_information()
    test_empty_profile()

    print("All score explanation tests passed!")