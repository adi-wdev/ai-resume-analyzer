from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    DateTime,
    Float,
    Integer,
    String
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from achievement_session_model import Base


class AchievementProgressSnapshot(Base):

    __tablename__ = "achievement_progress_snapshots"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    candidate_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        index=True
    )

    average_achievement_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    dimension_averages: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False
    )

    achievement_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    engine_version: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )