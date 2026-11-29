from evidence_classifier import (
    classify_evidence_line,
    classify_skill_evidence
)


def test_interest():
    result = classify_evidence_line(
        "Interested in learning Python."
    )
    assert result["evidence_type"] == "interest"


def test_learning():
    result = classify_evidence_line(
        "Currently learning Java."
    )
    assert result["evidence_type"] == "learning"


def test_project():
    result = classify_evidence_line(
        "Developed a web application using Python."
    )
    assert result["evidence_type"] == "project_experience"


def test_leadership():
    result = classify_evidence_line(
        "Led a team developing a Java application."
    )
    assert result["evidence_type"] == "leadership"


def test_negative():
    result = classify_evidence_line(
        "No practical experience with Python."
    )
    assert result["evidence_type"] == "negative"


def test_unclear_mention():
    result = classify_evidence_line(
        "Skills: Python, Java and SQL."
    )
    assert result["evidence_type"] == "mention"

def test_practical_exposure():
    result = classify_evidence_line(
        "Worked with Python for AI development."
    )

    assert result["evidence_type"] == "practical_exposure"


def test_database_management_is_not_leadership():
    result = classify_evidence_line(
        "Managed databases using PostgreSQL and SQL."
    )

    assert result["evidence_type"] == "practical_exposure"

def test_multiple_skills():
    evidence = {
        "Python": [
            "Developed a web application using Python.",
            "Currently learning Python."
        ],
        "Java": [
            "Interested in learning Java."
        ]
    }

    result = classify_skill_evidence(evidence)

    assert len(result["Python"]) == 2
    assert result["Python"][0]["evidence_type"] == "project_experience"
    assert result["Python"][1]["evidence_type"] == "learning"
    assert result["Java"][0]["evidence_type"] == "interest"


if __name__ == "__main__":
    test_interest()
    test_learning()
    test_project()
    test_leadership()
    test_negative()
    test_unclear_mention()
    test_multiple_skills()
    test_practical_exposure()
    test_database_management_is_not_leadership()

    print("All evidence classifier tests passed!")