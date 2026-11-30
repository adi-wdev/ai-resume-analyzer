from learning_recommender import generate_learning_roadmap


def test_docker_roadmap():

    result = generate_learning_roadmap(
        ["Docker"],
        ["Linux"]
    )

    assert result["total_skills_to_learn"] == 1
    assert result["total_estimated_hours"] == 20

    roadmap = result["learning_roadmap"][0]

    assert roadmap["skill"] == "Docker"
    assert roadmap["difficulty"] == "Intermediate"
    assert len(roadmap["learning_objectives"]) > 0
    assert len(roadmap["completion_milestones"]) > 0

    print("Docker roadmap test passed!")


def test_empty_skills():

    result = generate_learning_roadmap([])

    assert result["total_skills_to_learn"] == 0
    assert result["total_estimated_hours"] == 0

    print("Empty skills test passed!")


def test_unknown_skill():

    result = generate_learning_roadmap(["Kubernetes"])

    assert result["total_skills_to_learn"] == 1
    assert result["learning_roadmap"][0]["skill"] == "Kubernetes"

    print("Unknown skill test passed!")

def test_prerequisite_order():

    result = generate_learning_roadmap(
        ["Docker"],
        []
    )

    roadmap = result["learning_roadmap"]

    assert len(roadmap) == 2

    assert roadmap[0]["skill"] == "Linux"
    assert roadmap[1]["skill"] == "Docker"

    assert roadmap[0]["step"] == 1
    assert roadmap[1]["step"] == 2

    print("Prerequisite ordering test passed!")

def test_known_prerequisite():

    result = generate_learning_roadmap(
        ["Docker"],
        ["Linux"]
    )

    roadmap = result["learning_roadmap"]

    assert len(roadmap) == 1
    assert roadmap[0]["skill"] == "Docker"

    print("Known prerequisite test passed!")


test_docker_roadmap()
test_empty_skills()
test_unknown_skill()
test_prerequisite_order()
test_known_prerequisite()