from sqlalchemy import text

from database import SessionLocal
from achievement_progress_model import AchievementProgressSnapshot


def create_progress_snapshot(
    candidate_id,
    average_achievement_score,
    dimension_averages,
    achievement_count,
    engine_version
):
    db = SessionLocal()

    try:
        candidate_exists = db.execute(
            text("SELECT id FROM candidates WHERE id = :candidate_id"),
            {"candidate_id": candidate_id}
        ).scalar_one_or_none()

        if candidate_exists is None:
            raise ValueError(
                f"Candidate not found with ID: {candidate_id}"
            )

        snapshot = AchievementProgressSnapshot(
            candidate_id=candidate_id,
            average_achievement_score=average_achievement_score,
            dimension_averages=dimension_averages,
            achievement_count=achievement_count,
            engine_version=engine_version
        )

        db.add(snapshot)
        db.commit()
        db.refresh(snapshot)

        return snapshot

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_candidate_progress_snapshots(candidate_id):
    db = SessionLocal()

    try:
        return (
            db.query(AchievementProgressSnapshot)
            .filter(
                AchievementProgressSnapshot.candidate_id == candidate_id
            )
            .order_by(
                AchievementProgressSnapshot.recorded_at.asc(),
                AchievementProgressSnapshot.id.asc()
            )
            .all()
        )

    finally:
        db.close()