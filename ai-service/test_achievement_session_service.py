from database import SessionLocal
from achievement_session_model import AchievementSession

from achievement_session_service import (
    start_achievement_session,
    continue_achievement_session,
    retrieve_achievement_session
)


def test_multi_interaction_session():

    created = start_achievement_session(
        "Worked on backend development"
    )

    session_id = created["session_id"]

    print("PASS: Session created")

    # Interaction 1: Submit action.
    first_update = continue_achievement_session(
        session_id,
        {
            "action": "Developed REST APIs"
        }
    )

    assert first_update["candidate_answers"]["action"] == (
        "Developed REST APIs"
    )

    print("PASS: First interaction saved")

    # Interaction 2: Submit technology.
    second_update = continue_achievement_session(
        session_id,
        {
            "technology": "Java and Spring Boot"
        }
    )

    answers = second_update["candidate_answers"]

    assert answers["action"] == "Developed REST APIs"
    assert answers["technology"] == "Java and Spring Boot"

    print("PASS: Previous answers preserved")

    # Interaction 3: Retrieve saved session.
    retrieved = retrieve_achievement_session(session_id)

    assert retrieved["candidate_answers"] == answers

    print("PASS: Session retrieved successfully")

    assert retrieved["workflow_result"]["workflow_status"] == (
        "Additional Information Required"
    )

    print("PASS: Workflow state preserved")

    # Cleanup.
    db = SessionLocal()

    try:
        record = db.get(AchievementSession, session_id)

        if record:
            db.delete(record)
            db.commit()

    finally:
        db.close()

    print("PASS: Test session cleaned up")


if __name__ == "__main__":
    test_multi_interaction_session()
    print("\nALL SESSION SERVICE TESTS PASSED!")