import pytest

from database import SessionLocal
from achievement_session_model import AchievementSession

from achievement_session_repository import (
    create_achievement_session,
    get_achievement_session,
    update_achievement_session
)


@pytest.fixture
def session_id():
    session = create_achievement_session(
        "Worked on backend development"
    )

    test_session_id = session.session_id

    try:
        yield test_session_id

    finally:
        cleanup_test_session(test_session_id)


def test_create_session(session_id):
    session = get_achievement_session(session_id)

    assert session is not None
    assert session.session_id is not None
    assert session.original_statement == "Worked on backend development"
    assert session.candidate_answers == {}


def test_retrieve_session(session_id):
    session = get_achievement_session(session_id)

    assert session is not None
    assert session.original_statement == "Worked on backend development"


def test_update_session(session_id):
    answers = {
        "action": "Developed REST APIs",
        "technology": "Java and Spring Boot"
    }

    workflow_result = {
        "workflow_status": "Additional Information Required"
    }

    updated = update_achievement_session(
        session_id,
        answers,
        workflow_result
    )

    assert updated is not None
    assert updated.candidate_answers == answers
    assert updated.workflow_result == workflow_result


def cleanup_test_session(session_id):
    db = SessionLocal()

    try:
        session = db.get(AchievementSession, session_id)

        if session:
            db.delete(session)
            db.commit()

    finally:
        db.close()