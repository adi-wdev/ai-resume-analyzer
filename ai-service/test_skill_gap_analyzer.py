from skill_gap_analyzer import analyze_skill_gaps
import skill_gap_analyzer

def test_backend_skill_gaps():

    profile = {
        "skills": {
            "technical": [
                "Java",
                "Python",
                "SQL",
                "Git"
            ]
        }
    }

    result = analyze_skill_gaps(
        profile,
        "Backend Developer"
    )

    assert result["target_role"] == "Backend Developer"

    assert result["total_skill_gaps"] > 0

    missing_skills = [
        gap["skill"]
        for gap in result["skill_gaps"]
    ]

    assert "Spring Boot" in missing_skills
    assert "Docker" in missing_skills


def test_prerequisite_detection():

    profile = {
        "skills": {
            "technical": [
                "Python",
                "SQL",
                "Git"
            ]
        }
    }

    result = analyze_skill_gaps(
        profile,
        "Machine Learning Engineer"
    )

    assert result["total_skill_gaps"] > 0


def test_skill_priority_order():

    profile = {
        "skills": {
            "technical": []
        }
    }

    result = analyze_skill_gaps(
        profile,
        "Backend Developer"
    )

    gaps = result["skill_gaps"]

    # Separate skills into two groups.
    ready_skills = [
        gap for gap in gaps
        if not gap["missing_prerequisites"]
    ]

    blocked_skills = [
        gap for gap in gaps
        if gap["missing_prerequisites"]
    ]

    # Each group must be sorted by descending priority.
    ready_priorities = [
        gap["priority"] for gap in ready_skills
    ]

    blocked_priorities = [
        gap["priority"] for gap in blocked_skills
    ]

    assert ready_priorities == sorted(
        ready_priorities,
        reverse=True
    )

    assert blocked_priorities == sorted(
        blocked_priorities,
        reverse=True
    )

    # Skills without missing prerequisites come first.
    if ready_skills and blocked_skills:
        assert (
            gaps.index(ready_skills[-1])
            < gaps.index(blocked_skills[0])
        )

    print("Skill priority ordering test passed!")

def test_invalid_role():

    try:
        analyze_skill_gaps({}, "Astronaut")
        assert False, "Expected ValueError"

    except ValueError:
        pass


def test_complete_skill_profile():

    profile = {
        "skills": {
            "technical": [
                "Java",
                "Python",
                "SQL",
                "Spring Boot",
                "PostgreSQL",
                "Git",
                "Docker"
            ]
        }
    }

    result = analyze_skill_gaps(
        profile,
        "Backend Developer"
    )

    assert result["total_skill_gaps"] == 0
    assert result["skill_gaps"] == []

def test_missing_prerequisite_is_identified():

    profile = {
        "skills": {
            "technical": [
                "Java",
                "Python",
                "SQL",
                "Spring Boot",
                "PostgreSQL",
                "Git"
            ]
        }
    }

    result = analyze_skill_gaps(
        profile,
        "Backend Developer"
    )

    docker_gap = next(
        gap for gap in result["skill_gaps"]
        if gap["skill"] == "Docker"
    )

    assert "Linux" in docker_gap["missing_prerequisites"]

    print("Missing prerequisite detection passed!")

def test_learning_sequence():

    profile = {
        "skills": {
            "technical": [
                "Java",
                "Python",
                "SQL",
                "Spring Boot",
                "PostgreSQL",
                "Git"
            ]
        }
    }

    result = analyze_skill_gaps(
        profile,
        "Backend Developer"
    )

    sequence = result["learning_sequence"]

    skills = [
        item["skill"] for item in sequence
    ]

    assert "Linux" in skills
    assert "Docker" in skills

    assert skills.index("Linux") < skills.index("Docker")

    assert sequence[0]["step"] == 1

    print("Learning sequence test passed!")


def test_known_prerequisite_not_recommended():

    profile = {
        "skills": {
            "technical": [
                "Java",
                "Python",
                "SQL",
                "Spring Boot",
                "PostgreSQL",
                "Git",
                "Linux"
            ]
        }
    }

    result = analyze_skill_gaps(
        profile,
        "Backend Developer"
    )

    skills = [
        item["skill"]
        for item in result["learning_sequence"]
    ]

    assert "Linux" not in skills
    assert "Docker" in skills

    print("Known prerequisite test passed!")

def test_duplicate_prerequisite_prevention():

    profile = {
        "skills": {
            "technical": []
        }
    }

    result = skill_gap_analyzer.analyze_skill_gaps(
        profile,
        "Full Stack Developer"
    )

    sequence = result["learning_sequence"]

    skills = [
        item["skill"].casefold()
        for item in sequence
    ]

    assert len(skills) == len(set(skills))

    assert skills.count("javascript") == 1

    print("Duplicate prerequisite prevention passed!")

def test_circular_dependency_detection():

    original_prerequisites = (
        skill_gap_analyzer.SKILL_PREREQUISITES.copy()
    )

    try:
        skill_gap_analyzer.SKILL_PREREQUISITES.update({
            "SkillA": ["SkillB"],
            "SkillB": ["SkillA"]
        })

        try:
            skill_gap_analyzer.build_learning_sequence(
                ["SkillA"],
                []
            )

            assert False, "Expected circular dependency error"

        except ValueError as error:
            assert "Circular skill dependency detected" in str(error)

    finally:
        skill_gap_analyzer.SKILL_PREREQUISITES.clear()
        skill_gap_analyzer.SKILL_PREREQUISITES.update(
            original_prerequisites
        )

    print("Circular dependency detection passed!")

if __name__ == "__main__":

    test_backend_skill_gaps()
    test_prerequisite_detection()
    test_skill_priority_order()
    test_invalid_role()
    test_complete_skill_profile()
    test_missing_prerequisite_is_identified()
    test_learning_sequence()
    test_known_prerequisite_not_recommended()
    test_duplicate_prerequisite_prevention()
    test_circular_dependency_detection()

    print("All skill gap analyzer tests passed!")

