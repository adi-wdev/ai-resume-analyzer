from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


# --------------------------------------------------
# Mock Unified Intelligence Result
# --------------------------------------------------

def mock_unified_result():

    return {
        "engine": "CareerIQ Unified Career Intelligence",
        "engine_version": "1.1",

        "candidate_overview": {
            "candidate_name": "Alex Candidate",
            "target_role": "Backend Developer",
            "detected_skill_count": 7,
            "project_count": 1,
            "professional_experience_count": 0,
            "profile_id": "test-profile-id"
        },

        "candidate_intelligence": {
            "engine_version": "2.1"
        },

        "career_readiness": {
            "readiness_score": 67.71
        },

        "skill_gap_analysis": {
            "total_skill_gaps": 2
        },

        "achievement_intelligence": {
            "achievement_count": 3
        },

        "career_development_plan": {
            "total_skills_to_learn": 2
        },

        "career_explanations": {
            "target_role": "Backend Developer",
            "missing_skills": ["Docker"],
            "weak_evidence_skills": ["SQL"],
            "supported_skills": ["Java"]
        },

        "unified_development_strategy": {
            "strategy_version": "1.0",
            "skill_development_actions": [],
            "learning_sequence": [],
            "recommended_actions": []
        },

        "intelligence_summary": {
            "key_observations": [],
            "prioritized_actions": []
        },

        "trust_and_reliability": {
            "human_review_required": True
        }
    }


# --------------------------------------------------
# Successful API Tests
# --------------------------------------------------

def test_unified_career_intelligence_api_success(monkeypatch):

    monkeypatch.setattr(
        main,
        "generate_unified_career_intelligence",
        lambda **kwargs: mock_unified_result()
    )

    response = client.post(
        "/unified-career-intelligence",
        json={
            "resume_text": "Java Python SQL Spring Boot",
            "target_role": "Backend Developer",
            "candidate_name": "Alex Candidate"
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["message"] == (
        "Unified career intelligence report generated successfully"
    )

    result = body["result"]

    assert result["engine"] == (
        "CareerIQ Unified Career Intelligence"
    )

    assert result["engine_version"] == "1.1"

    assert result["career_readiness"]["readiness_score"] == 67.71

    assert "career_explanations" in result

    assert result["career_explanations"]["missing_skills"] == [
        "Docker"
    ]

    assert "unified_development_strategy" in result

    assert "skill_development_actions" in (
        result["unified_development_strategy"]
    )

    assert result["trust_and_reliability"]["human_review_required"] is True


def test_api_passes_all_optional_fields_to_engine(monkeypatch):

    captured = {}

    def mock_engine(**kwargs):
        captured.update(kwargs)
        return mock_unified_result()

    monkeypatch.setattr(
        main,
        "generate_unified_career_intelligence",
        mock_engine
    )

    response = client.post(
        "/unified-career-intelligence",
        json={
            "resume_text": "Java developer with Spring Boot experience",
            "target_role": "Backend Developer",
            "candidate_name": "Alex",
            "achievements": [
                "Improved API response time by 30%"
            ],
            "candidate_facts": {
                "technology": "Spring Boot",
                "impact": "30% improvement"
            }
        }
    )

    assert response.status_code == 200

    assert captured["resume_text"] == (
        "Java developer with Spring Boot experience"
    )

    assert captured["target_role"] == "Backend Developer"

    assert captured["candidate_name"] == "Alex"

    assert captured["achievements"] == [
        "Improved API response time by 30%"
    ]

    assert captured["candidate_facts"]["technology"] == "Spring Boot"


def test_api_preserves_none_achievements_when_not_provided(monkeypatch):

    captured = {}

    def mock_engine(**kwargs):
        captured.update(kwargs)
        return mock_unified_result()

    monkeypatch.setattr(
        main,
        "generate_unified_career_intelligence",
        mock_engine
    )

    response = client.post(
        "/unified-career-intelligence",
        json={
            "resume_text": "Java developer",
            "target_role": "Backend Developer"
        }
    )

    assert response.status_code == 200

    assert captured["achievements"] is None
    assert captured["candidate_name"] is None
    assert captured["candidate_facts"] is None


# --------------------------------------------------
# Validation Tests
# --------------------------------------------------

def test_api_rejects_empty_resume():

    response = client.post(
        "/unified-career-intelligence",
        json={
            "resume_text": "",
            "target_role": "Backend Developer"
        }
    )

    assert response.status_code == 422


def test_api_rejects_missing_target_role():

    response = client.post(
        "/unified-career-intelligence",
        json={
            "resume_text": "Java developer"
        }
    )

    assert response.status_code == 422


def test_api_rejects_empty_target_role():

    response = client.post(
        "/unified-career-intelligence",
        json={
            "resume_text": "Java developer",
            "target_role": ""
        }
    )

    assert response.status_code == 422


def test_api_rejects_missing_resume():

    response = client.post(
        "/unified-career-intelligence",
        json={
            "target_role": "Backend Developer"
        }
    )

    assert response.status_code == 422


# --------------------------------------------------
# Engine Error Handling
# --------------------------------------------------

def test_api_handles_invalid_target_role(monkeypatch):

    def mock_engine(**kwargs):
        raise ValueError("Unsupported target role.")

    monkeypatch.setattr(
        main,
        "generate_unified_career_intelligence",
        mock_engine
    )

    response = client.post(
        "/unified-career-intelligence",
        json={
            "resume_text": "Java developer",
            "target_role": "Unsupported Role"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Unsupported target role."
    )
