from skill_extractor import extract_skills, categorize_skills


def test_basic_skill_extraction():

    text = "Experienced in Java, Python and Docker."

    skills = extract_skills(text)

    assert "Java" in skills
    assert "Python" in skills
    assert "Docker" in skills

    print("Basic skill extraction test passed!")


def test_case_insensitive_extraction():

    text = "JAVA PYTHON DOCKER"

    skills = extract_skills(text)

    assert "Java" in skills
    assert "Python" in skills
    assert "Docker" in skills

    print("Case insensitive test passed!")


def test_linux_extraction():

    text = "Experienced in Linux administration."

    skills = extract_skills(text)

    assert "Linux" in skills

    print("Linux extraction test passed!")


def test_unknown_text():

    text = "I enjoy reading books and playing football."

    skills = extract_skills(text)

    assert skills == []

    print("Unknown text test passed!")


def test_duplicate_prevention():

    text = "Java Java Java and Python Python"

    skills = extract_skills(text)

    assert skills.count("Java") == 1
    assert skills.count("Python") == 1

    print("Duplicate prevention test passed!")


def test_skill_categorization():

    skills = [
        "Java",
        "Python",
        "Docker",
        "Linux",
        "AWS"
    ]

    categories = categorize_skills(skills)

    assert "Java" in categories["Programming"]
    assert "Python" in categories["Programming"]

    assert "Docker" in categories["Cloud & DevOps"]
    assert "Linux" in categories["Cloud & DevOps"]
    assert "AWS" in categories["Cloud & DevOps"]

    print("Skill categorization test passed!")


test_basic_skill_extraction()
test_case_insensitive_extraction()
test_linux_extraction()
test_unknown_text()
test_duplicate_prevention()
test_skill_categorization()