from ats_checker import check_ats_compatibility


def test_empty_resume():

    result = check_ats_compatibility("")

    assert result["ats_score"] == 0
    assert result["category"] == "Not Analyzed"
    assert result["total_checks_passed"] == 0

    print("Empty resume test passed!")


def test_complete_resume():

    resume = """
    Email: candidate@gmail.com
    Phone: +91 9876543210

    Professional Summary
    Software developer with technical experience.

    Skills
    Java Python Docker

    Education
    BTech Computer Science

    Experience
    Developed backend applications.

    Projects
    Built an AI application.
    """

    result = check_ats_compatibility(resume)

    assert result["ats_score"] == 100
    assert result["category"] == "Excellent"
    assert result["total_checks_passed"] == 7

    print("Complete resume test passed!")


def test_missing_contact_information():

    resume = """
    Skills
    Java Python

    Education
    BTech

    Experience
    Developed applications.

    Projects
    Built software.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["contact_information"] == 0
    assert any(
        "email" in suggestion.lower()
        for suggestion in result["suggestions"]
    )

    print("Missing contact information test passed!")


def test_missing_skills_section():

    resume = """
    Email: candidate@gmail.com
    Phone: 9876543210

    Education
    BTech

    Experience
    Developed applications.

    Projects
    Built software.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["skills"] == 0

    print("Missing skills section test passed!")


def test_missing_education_section():

    resume = """
    Email: candidate@gmail.com
    Phone: 9876543210

    Skills
    Java Python

    Experience
    Developed applications.

    Projects
    Built software.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["education"] == 0

    print("Missing education section test passed!")


def test_missing_experience_section():

    resume = """
    Email: candidate@gmail.com
    Phone: 9876543210

    Skills
    Java Python

    Education
    BTech

    Projects
    Created an application.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["experience"] == 0

    print("Missing experience section test passed!")


def test_missing_projects_section():

    resume = """
    Email: candidate@gmail.com
    Phone: 9876543210

    Skills
    Java Python

    Education
    BTech

    Experience
    Developed applications.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["projects"] == 0

    print("Missing projects section test passed!")


def test_missing_action_words():

    resume = """
    Email: candidate@gmail.com
    Phone: 9876543210

    Skills
    Java Python

    Education
    BTech

    Experience
    Software development responsibilities.

    Projects
    AI Resume Analyzer.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["action_words"] == 0

    print("Missing action words test passed!")


def test_indian_phone_number():

    resume = """
    Email: candidate@gmail.com
    Phone: +91 9876543210

    Skills
    Java
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["contact_information"] == 20

    print("Indian phone number test passed!")


def test_score_breakdown():

    resume = """
    Email: candidate@gmail.com
    Phone: 9876543210

    Skills
    Java

    Education
    BTech

    Experience
    Developed applications.

    Projects
    Built software.
    """

    result = check_ats_compatibility(resume)

    breakdown = result["score_breakdown"]

    assert sum(breakdown.values()) == result["ats_score"]

    print("Score breakdown test passed!")

def test_experience_false_positive():

    resume = """
    My previous experience includes working with Java.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["experience"] == 0

    print("Experience false positive test passed!")


def test_action_word_false_positive():

    resume = """
    Skills
    Java

    Education
    BTech

    Experience
    Recreated an existing application.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["action_words"] == 0

    print("Action word false positive test passed!")

def test_section_heading_false_positives():

    resume = """
    My education includes computer science.
    I have skills in Java and Python.
    I completed several personal projects.
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["skills"] == 0
    assert result["score_breakdown"]["education"] == 0
    assert result["score_breakdown"]["projects"] == 0

    print("Section heading false positive test passed!")

def test_email_only():

    resume = """
    Email: candidate@gmail.com

    Skills
    Java
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["contact_information"] == 10
    assert any(
        "phone" in suggestion.lower()
        for suggestion in result["suggestions"]
    )

    print("Email-only contact scoring test passed!")


def test_phone_only():

    resume = """
    Phone: +91 9876543210

    Skills
    Java
    """

    result = check_ats_compatibility(resume)

    assert result["score_breakdown"]["contact_information"] == 10
    assert any(
        "email" in suggestion.lower()
        for suggestion in result["suggestions"]
    )

    print("Phone-only contact scoring test passed!")

def test_formatting_analysis():

    resume = """
    Email: candidate@gmail.com
    Phone: 9876543210

    Skills
    Java Python

    Education
    BTech Computer Science

    Experience
    Developed backend applications.

    Projects
    Built an AI application.
    """

    result = check_ats_compatibility(resume)

    assert "formatting_analysis" in result
    assert "formatting_issues" in result["formatting_analysis"]

    print("Formatting analysis structure test passed!")

def test_excessive_blank_lines():
    resume = "Skills\n\n\n\nEducation"
    result = check_ats_compatibility(resume)

    assert any(
        "blank lines" in issue
        for issue in result["formatting_analysis"]["formatting_issues"]
    )

    print("Excessive blank lines test passed!")


def test_long_lines():
    resume = "A" * 250
    result = check_ats_compatibility(resume)

    assert any(
        "long text lines" in issue
        for issue in result["formatting_analysis"]["formatting_issues"]
    )

    print("Long lines test passed!")


def test_special_characters():
    resume = "@#$%^&*" * 30
    result = check_ats_compatibility(resume)

    assert any(
        "special characters" in issue
        for issue in result["formatting_analysis"]["formatting_issues"]
    )

    print("Special characters test passed!")


def test_clean_formatting():
    resume = """
    Skills
    Java Python

    Education
    BTech Computer Science
    """

    result = check_ats_compatibility(resume)

    assert result["formatting_analysis"]["total_issues"] == 0

    print("Clean formatting test passed!")

test_empty_resume()
test_complete_resume()
test_missing_contact_information()
test_missing_skills_section()
test_missing_education_section()
test_missing_experience_section()
test_missing_projects_section()
test_missing_action_words()
test_indian_phone_number()
test_score_breakdown()
test_experience_false_positive()
test_action_word_false_positive()
test_section_heading_false_positives()
test_email_only()
test_phone_only()
test_formatting_analysis()
test_excessive_blank_lines()
test_long_lines()
test_special_characters()
test_clean_formatting()