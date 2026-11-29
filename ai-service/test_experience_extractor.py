from datetime import date

from experience_extractor import (
    extract_experience,
    calculate_experience_duration
)

def test_basic_experience():

    sections = {
        "experience": [
            "Software Engineer Intern | Google",
            "June 2025 - August 2025",
            "Developed REST APIs using Java.",
            "Improved application performance."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 1

    assert result[0]["job_title"] == "Software Engineer Intern"
    assert result[0]["company"] == "Google"
    assert result[0]["start_date"] == "June 2025"
    assert result[0]["end_date"] == "August 2025"
    assert result[0]["employment_status"] == "Completed"

    assert len(result[0]["responsibilities"]) == 1
    assert len(result[0]["achievements"]) == 1

def test_current_experience():

    sections = {
        "experience": [
            "Backend Developer at Microsoft",
            "January 2025 - Present",
            "Building backend services using Java."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 1
    assert result[0]["company"] == "Microsoft"
    assert result[0]["employment_status"] == "Current"


def test_multiple_experiences():

    sections = {
        "experience": [
            "Backend Developer | Google",
            "2024 - 2025",
            "Developed APIs.",
            "Software Developer | Amazon",
            "2025 - Present",
            "Built backend services."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 2
    assert result[0]["company"] == "Google"
    assert result[1]["company"] == "Amazon"


def test_empty_experience():

    result = extract_experience({})

    assert result == []


def test_unrecognized_experience_format():

    sections = {
        "experience": [
            "Worked on backend development using Java."
        ]
    }

    result = extract_experience(sections)

    assert result == []

def test_numeric_date_format():

    sections = {
        "experience": [
            "Software Engineer Intern | Google",
            "06/2024 - 08/2025",
            "Developed backend services."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 1
    assert result[0]["start_date"] == "06/2024"
    assert result[0]["end_date"] == "08/2025"
    assert result[0]["employment_status"] == "Completed"

def test_numeric_current_date():

    sections = {
        "experience": [
            "Backend Developer | Microsoft",
            "01/2025 - Present",
            "Building backend services."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 1
    assert result[0]["start_date"] == "01/2025"
    assert result[0]["employment_status"] == "Current"

def test_experience_duration():

    result = calculate_experience_duration(
        "June 2025",
        "August 2025"
    )

    assert result["duration_months"] == 2
    assert result["duration_years"] == 0.17


def test_numeric_experience_duration():

    result = calculate_experience_duration(
        "06/2024",
        "08/2025"
    )

    assert result["duration_months"] == 14


def test_year_only_duration():

    result = calculate_experience_duration(
        "2023",
        "2025"
    )

    assert result["duration_years"] == 2
    assert result["precision"] == "year"


def test_current_experience_duration():

    result = calculate_experience_duration(
        "January 2025",
        "Present",
        reference_date=date(2025, 8, 1)
    )

    assert result["duration_months"] == 7

def test_achievement_extraction():

    sections = {
        "experience": [
            "Software Engineer Intern | Google",
            "June 2025 - August 2025",
            "Developed REST APIs using Java.",
            "Reduced API response time by 30%.",
            "Improved application performance."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 1

    assert len(result[0]["responsibilities"]) == 1

    assert len(result[0]["achievements"]) == 2

    assert "30%" in result[0]["achievements"][0]

def test_invalid_date():

    result = calculate_experience_duration(
        "15/2025",
        "08/2026"
    )

    assert result is None


def test_negative_duration():

    result = calculate_experience_duration(
        "August 2025",
        "June 2025"
    )

    assert result is None


def test_duration_in_extracted_record():

    sections = {
        "experience": [
            "Software Engineer Intern | Google",
            "June 2025 - August 2025",
            "Developed REST APIs."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 1
    assert result[0]["duration"]["duration_months"] == 2

def test_quantified_achievement_extraction():

    sections = {
        "experience": [
            "Software Engineer Intern | Google",
            "June 2025 - August 2025",
            "Developed REST APIs using Java.",
            "Reduced API response time by 35%.",
            "Improved system performance."
        ]
    }

    result = extract_experience(sections)

    assert len(result) == 1

    assert len(result[0]["achievements"]) == 2

    metrics = result[0]["achievement_metrics"]

    assert len(metrics) == 1
    assert "35%" in metrics[0]["metrics"]

if __name__ == "__main__":

    test_basic_experience()
    test_current_experience()
    test_multiple_experiences()
    test_empty_experience()
    test_unrecognized_experience_format()

    test_numeric_date_format()
    test_numeric_current_date()

    test_experience_duration()
    test_numeric_experience_duration()
    test_year_only_duration()
    test_current_experience_duration()

    test_achievement_extraction()
    test_quantified_achievement_extraction()

    test_invalid_date()
    test_negative_duration()
    test_duration_in_extracted_record()

    print("All experience extractor tests passed!")