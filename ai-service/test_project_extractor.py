from project_extractor import extract_projects


def test_single_project():
    result = extract_projects({"projects": [
        "AI Career Intelligence Platform",
        "Developed backend applications using Java.",
        "Built REST APIs using Spring Boot.",
    ]})
    assert len(result) == 1
    assert result[0]["project_name"] == "AI Career Intelligence Platform"
    assert result[0]["title_provided"] is True
    assert len(result[0]["description"]) == 2
    assert "Java" in result[0]["technologies"]
    assert "Spring Boot" in result[0]["technologies"]


def test_multiple_projects():
    result = extract_projects({"projects": [
        "AI Resume Analyzer", "Built a resume analysis system using Python.",
        "Student Management System", "Developed CRUD operations using Java.",
    ]})
    assert len(result) == 2
    assert result[0]["project_name"] == "AI Resume Analyzer"
    assert result[1]["project_name"] == "Student Management System"
    assert "Python" in result[0]["technologies"]
    assert "Java" in result[1]["technologies"]


def test_empty_projects():
    assert extract_projects({}) == []


def test_project_title_does_not_count_as_technology():
    result = extract_projects({"projects": [
        "AI Career Intelligence Platform",
        "Created a career management website.",
    ]})
    assert "Artificial Intelligence" not in result[0]["technologies"]


def test_action_led_description_without_title_is_preserved():
    result = extract_projects({"projects": [
        "Developed a REST API using Java and Spring Boot.",
        "Used PostgreSQL for data persistence and Git for version control.",
    ]})
    assert len(result) == 1
    assert result[0]["title_provided"] is False
    assert result[0]["project_name"] == "Project (title not specified)"
    assert len(result[0]["description"]) == 2
    assert {"Java", "Spring Boot", "PostgreSQL", "Git"}.issubset(
        set(result[0]["technologies"])
    )
