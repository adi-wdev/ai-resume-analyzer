from datetime import date

from career_timeline import build_career_timeline


def test_chronological_timeline():

    experiences = [
        {
            "job_title": "Developer",
            "company": "Company B",
            "start_date": "January 2023",
            "end_date": "December 2023"
        },
        {
            "job_title": "Intern",
            "company": "Company A",
            "start_date": "January 2021",
            "end_date": "December 2022"
        }
    ]

    result = build_career_timeline(experiences)

    assert result["timeline"][0]["company"] == "Company A"
    assert result["timeline"][1]["company"] == "Company B"


def test_employment_gap():

    experiences = [
        {
            "job_title": "Developer",
            "company": "Company A",
            "start_date": "January 2021",
            "end_date": "December 2022"
        },
        {
            "job_title": "Engineer",
            "company": "Company B",
            "start_date": "June 2023",
            "end_date": "December 2024"
        }
    ]

    result = build_career_timeline(experiences)

    assert result["summary"]["total_gaps"] == 1
    assert result["employment_gaps"][0]["gap_months"] == 5


def test_overlapping_employment():

    experiences = [
        {
            "job_title": "Developer",
            "company": "Company A",
            "start_date": "January 2022",
            "end_date": "December 2023"
        },
        {
            "job_title": "Consultant",
            "company": "Company B",
            "start_date": "June 2023",
            "end_date": "December 2024"
        }
    ]

    result = build_career_timeline(experiences)

    assert result["summary"]["total_overlaps"] == 1


def test_current_employment():

    experiences = [
        {
            "job_title": "Engineer",
            "company": "Company A",
            "start_date": "January 2025",
            "end_date": "Present"
        }
    ]

    result = build_career_timeline(
        experiences,
        reference_date=date(2025, 12, 1)
    )

    assert result["summary"]["total_jobs"] == 1


def test_empty_experience():

    result = build_career_timeline([])

    assert result["summary"]["total_jobs"] == 0
    assert result["summary"]["total_gaps"] == 0

def test_multiple_overlapping_jobs():

    experiences = [
        {
            "job_title": "Developer",
            "company": "Company A",
            "start_date": "January 2022",
            "end_date": "December 2024"
        },
        {
            "job_title": "Consultant",
            "company": "Company B",
            "start_date": "January 2023",
            "end_date": "December 2023"
        },
        {
            "job_title": "Engineer",
            "company": "Company C",
            "start_date": "June 2023",
            "end_date": "December 2025"
        }
    ]

    result = build_career_timeline(experiences)

    assert result["summary"]["total_overlaps"] == 3

if __name__ == "__main__":

    test_chronological_timeline()
    test_employment_gap()
    test_overlapping_employment()
    test_current_employment()
    test_empty_experience()
    test_multiple_overlapping_jobs()

    print("All career timeline tests passed!")
