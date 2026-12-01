from database import SessionLocal
from achievement_session_model import AchievementSession

from achievement_session_repository import (
    create_achievement_session,
    get_achievement_session,
    update_achievement_session
)


def test_create_session():
    session = create_achievement_session(
        "Worked on backend development"
    )

    assert session.session_id is not None
    assert session.original_statement == "Worked on backend development"
    assert session.candidate_answers == {}

    print("PASS: Achievement session created")

    return session.session_id


def test_retrieve_session(session_id):
    session = get_achievement_session(session_id)

    assert session is not None
    assert session.original_statement == "Worked on backend development"

    print("PASS: Achievement session retrieved")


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

    print("PASS: Achievement session updated")


def cleanup_test_session(session_id):
    db = SessionLocal()

    try:
        session = db.get(AchievementSession, session_id)

        if session:
            db.delete(session)
            db.commit()

        print("PASS: Test session cleaned up")

    finally:
        db.close()


if __name__ == "__main__":
    session_id = test_create_session()

    try:
        test_retrieve_session(session_id)
        test_update_session(session_id)
        test_retrieve_session(session_id)

    finally:
        cleanup_test_session(session_id)

    print("\nALL REPOSITORY TESTS PASSED!")