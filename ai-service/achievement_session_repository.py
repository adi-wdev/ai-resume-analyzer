from database import SessionLocal
from achievement_session_model import AchievementSession


def create_achievement_session(original_statement):
    db = SessionLocal()

    try:
        session = AchievementSession(
            original_statement=original_statement,
            candidate_answers={},
            workflow_result=None
        )

        db.add(session)
        db.commit()
        db.refresh(session)

        return session

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_achievement_session(session_id):
    db = SessionLocal()

    try:
        return db.get(AchievementSession, session_id)

    finally:
        db.close()


def update_achievement_session(
    session_id,
    candidate_answers,
    workflow_result
):
    db = SessionLocal()

    try:
        session = db.get(AchievementSession, session_id)

        if session is None:
            return None

        session.candidate_answers = candidate_answers
        session.workflow_result = workflow_result

        db.commit()
        db.refresh(session)

        return session

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()