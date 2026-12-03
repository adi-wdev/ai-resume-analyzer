from evidence_extractor import extract_skill_evidence


def test_extract_basic_skill_evidence():

    resume = """
    PROJECTS
    Developed backend applications using Java.
    Built data analysis projects using Python.
    """

    result = extract_skill_evidence(resume)

    assert "Java" in result
    assert "Python" in result

    assert result["Java"] == [
        "Developed backend applications using Java."
    ]

    assert result["Python"] == [
        "Built data analysis projects using Python."
    ]


def test_extract_sentence_level_evidence():

    resume = """
    PROJECTS
    Developed applications using Python.
    Integrated PostgreSQL for data persistence.
    """

    result = extract_skill_evidence(resume)

    assert result["Python"] == [
        "Developed applications using Python."
    ]

    assert result["PostgreSQL"] == [
        "Integrated PostgreSQL for data persistence."
    ]


def test_ignore_skill_in_project_title():

    resume = """
    PROJECTS
    AI Resume Analyzer:
    Developed a resume analysis application using Python.
    """

    result = extract_skill_evidence(resume)

    assert "Python" in result

    # A project title alone should not establish skill evidence.
    assert "Artificial Intelligence" not in result


def test_multiple_skills_in_same_sentence():

    resume = """
    PROJECTS
    Developed backend applications using Java and Spring Boot.
    """

    result = extract_skill_evidence(resume)

    assert result["Java"] == [
        "Developed backend applications using Java and Spring Boot."
    ]

    assert result["Spring Boot"] == [
        "Developed backend applications using Java and Spring Boot."
    ]


def test_duplicate_evidence_prevention():

    resume = """
    PROJECTS
    Developed applications using Python.
    Developed applications using Python.
    """

    result = extract_skill_evidence(resume)

    assert len(result["Python"]) == 1


def test_maximum_three_evidence_sentences():

    resume = """
    PROJECTS
    Developed applications using Python.
    Built automation tools using Python.
    Created APIs using Python.
    Deployed services using Python.
    """

    result = extract_skill_evidence(resume)

    assert len(result["Python"]) == 3


def test_skills_section_mentions_are_preserved():

    resume = """
    SKILLS
    Java, Python, SQL
    """

    result = extract_skill_evidence(resume)

    assert "Java" in result
    assert "Python" in result
    assert "SQL" in result


def test_empty_resume():

    result = extract_skill_evidence("")

    assert result == {}