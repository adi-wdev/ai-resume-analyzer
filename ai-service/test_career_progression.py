from career_progression import build_career_progression


def test_promotion_detection():

    experiences = [
        {
            "job_title": "Software Engineer",
            "company": "Company A",
            "start_date": "January 2022"
        },
        {
            "job_title": "Senior Software Engineer",
            "company": "Company B",
            "start_date": "January 2024"
        }
    ]

    result = build_career_progression(experiences)

    assert result["summary"]["promotion_signals"] == 1


def test_career_transition():

    experiences = [
        {
            "job_title": "Software Engineer",
            "company": "Company A",
            "start_date": "January 2022"
        },
        {
            "job_title": "Data Scientist",
            "company": "Company B",
            "start_date": "January 2024"
        }
    ]

    result = build_career_progression(experiences)

    assert result["summary"]["career_domain_transitions"] == 1


def test_leadership_growth():

    experiences = [
        {
            "job_title": "Software Engineer",
            "company": "Company A",
            "start_date": "January 2022",
            "responsibilities": [],
            "achievements": []
        },
        {
            "job_title": "Technical Lead",
            "company": "Company B",
            "start_date": "January 2024",
            "responsibilities": ["Led a team of five developers"],
            "achievements": []
        }
    ]

    result = build_career_progression(experiences)

    assert result["summary"]["leadership_growth_signals"] == 1


def test_multiple_roles():

    experiences = [
        {
            "job_title": "Intern",
            "company": "Company A",
            "start_date": "January 2021"
        },
        {
            "job_title": "Software Engineer",
            "company": "Company B",
            "start_date": "January 2022"
        },
        {
            "job_title": "Senior Software Engineer",
            "company": "Company C",
            "start_date": "January 2024"
        }
    ]

    result = build_career_progression(experiences)

    assert result["summary"]["total_roles"] == 3
    assert result["summary"]["total_transitions_analyzed"] == 2


def test_empty_experience():

    result = build_career_progression([])

    assert result["summary"]["total_roles"] == 0
    assert result["summary"]["promotion_signals"] == 0

def test_chronological_ordering():

    experiences = [
        {
            "job_title": "Senior Software Engineer",
            "company": "Company B",
            "start_date": "January 2024"
        },
        {
            "job_title": "Software Engineer",
            "company": "Company A",
            "start_date": "January 2022"
        }
    ]

    result = build_career_progression(experiences)

    first_transition = result["progression"][0]

    assert first_transition["from"]["company"] == "Company A"
    assert first_transition["to"]["company"] == "Company B"

def test_unknown_job_titles():

    experiences = [
        {
            "job_title": "Technology Professional",
            "company": "Company A",
            "start_date": "January 2022"
        },
        {
            "job_title": "Technology Specialist",
            "company": "Company B",
            "start_date": "January 2024"
        }
    ]

    result = build_career_progression(experiences)

    assert result["progression"][0]["seniority_change"] is None

def test_missing_dates():

    experiences = [
        {
            "job_title": "Software Engineer",
            "company": "Company A"
        },
        {
            "job_title": "Senior Software Engineer",
            "company": "Company B",
            "start_date": "January 2024"
        }
    ]

    result = build_career_progression(experiences)

    assert result["summary"]["invalid_records"] == 1
    assert result["summary"]["total_roles"] == 1

def test_missing_responsibilities():

    experiences = [
        {
            "job_title": "Software Engineer",
            "company": "Company A",
            "start_date": "January 2022"
        },
        {
            "job_title": "Technical Lead",
            "company": "Company B",
            "start_date": "January 2024"
        }
    ]

    result = build_career_progression(experiences)

    assert result["summary"]["total_roles"] == 2

if __name__ == "__main__":

    test_promotion_detection()
    test_career_transition()
    test_leadership_growth()
    test_multiple_roles()
    test_empty_experience()
    test_chronological_ordering()
    test_unknown_job_titles()
    test_missing_dates()
    test_missing_responsibilities()

    print("All career progression tests passed!")