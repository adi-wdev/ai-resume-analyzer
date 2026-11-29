from project_extractor import extract_projects


def test_single_project():

    sections = {
        "projects": [
            "AI Career Intelligence Platform",
            "Developed backend applications using Java.",
            "Built REST APIs using Spring Boot."
        ]
    }

    result = extract_projects(sections)

    assert len(result) == 1

    project = result[0]

    assert project["project_name"] == "AI Career Intelligence Platform"

    assert len(project["description"]) == 2

    assert "Java" in project["technologies"]
    assert "Spring Boot" in project["technologies"]


def test_multiple_projects():

    sections = {
        "projects": [
            "AI Resume Analyzer",
            "Built a resume analysis system using Python.",
            "Student Management System",
            "Developed CRUD operations using Java."
        ]
    }

    result = extract_projects(sections)

    assert len(result) == 2

    assert result[0]["project_name"] == "AI Resume Analyzer"
    assert result[1]["project_name"] == "Student Management System"

    assert "Python" in result[0]["technologies"]
    assert "Java" in result[1]["technologies"]


def test_empty_projects():

    result = extract_projects({})

    assert result == []


def test_project_title_does_not_count_as_technology():

    sections = {
        "projects": [
            "AI Career Intelligence Platform",
            "Created a career management website."
        ]
    }

    result = extract_projects(sections)

    assert "Artificial Intelligence" not in result[0]["technologies"]


if __name__ == "__main__":

    test_single_project()
    test_multiple_projects()
    test_empty_projects()
    test_project_title_does_not_count_as_technology()

    print("All project extractor tests passed!")