from resume_section_parser import (
    detect_section,
    parse_resume_sections
)


def test_section_detection():

    assert detect_section("SKILLS") == "skills"
    assert detect_section("EDUCATION") == "education"
    assert detect_section("PROJECTS") == "projects"
    assert detect_section("WORK EXPERIENCE") == "experience"
    assert detect_section("CERTIFICATIONS") == "certifications"


def test_resume_parsing():

    resume = """
    Aditya Kumar

    EDUCATION
    B.Tech Computer Science

    SKILLS
    Java, Python, SQL

    PROJECTS
    AI Career Intelligence Platform
    Developed backend applications using Java.

    EXPERIENCE
    Software Developer Intern
    """

    result = parse_resume_sections(resume)

    assert "B.Tech Computer Science" in result["education"]

    assert "Java, Python, SQL" in result["skills"]

    assert "AI Career Intelligence Platform" in result["projects"]

    assert "Developed backend applications using Java." in result["projects"]

    assert "Software Developer Intern" in result["experience"]


def test_unknown_section():

    resume = """
    Aditya Kumar

    Some random information
    """

    result = parse_resume_sections(resume)

    assert "Some random information" in result["other"]


if __name__ == "__main__":

    test_section_detection()
    test_resume_parsing()
    test_unknown_section()

    print("All resume section parser tests passed!")
