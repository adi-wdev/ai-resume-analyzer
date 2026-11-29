from datetime import date
from experience_calculator import calculate_total_experience


def test_single_experience():

    experiences = [
        {
            "start_date": "January 2022",
            "end_date": "December 2023"
        }
    ]

    result = calculate_total_experience(experiences)

    assert result["total_months"] == 24


def test_overlapping_experience():

    experiences = [
        {
            "start_date": "January 2022",
            "end_date": "December 2023"
        },
        {
            "start_date": "January 2023",
            "end_date": "December 2024"
        }
    ]

    result = calculate_total_experience(experiences)

    assert result["total_months"] == 36


def test_non_overlapping_experience():

    experiences = [
        {
            "start_date": "January 2022",
            "end_date": "December 2022"
        },
        {
            "start_date": "January 2023",
            "end_date": "December 2023"
        }
    ]

    result = calculate_total_experience(experiences)

    assert result["total_months"] == 24


def test_current_experience():

    experiences = [
        {
            "start_date": "January 2025",
            "end_date": "Present"
        }
    ]

    result = calculate_total_experience(
        experiences,
        reference_date=date(2025, 12, 1)
    )

    assert result["total_months"] == 12

def test_year_only_experience():

    experiences = [
        {
            "start_date": "2022",
            "end_date": "2024"
        },
        {
            "start_date": "January 2025",
            "end_date": "December 2025"
        }
    ]

    result = calculate_total_experience(experiences)

    assert result["total_months"] == 12
    assert result["insufficient_precision_records"] == 1

def test_empty_experience():

    result = calculate_total_experience([])

    assert result["total_months"] == 0

def test_consecutive_experience():

    experiences = [
        {
            "start_date": "January 2022",
            "end_date": "December 2022"
        },
        {
            "start_date": "January 2023",
            "end_date": "December 2023"
        }
    ]

    result = calculate_total_experience(experiences)

    assert result["total_months"] == 24
    assert result["overlapping_periods_merged"] == 0

if __name__ == "__main__":

    test_single_experience()
    test_overlapping_experience()
    test_non_overlapping_experience()
    test_current_experience()
    test_empty_experience()
    test_consecutive_experience()
    test_year_only_experience()

    print("All experience calculator tests passed!")