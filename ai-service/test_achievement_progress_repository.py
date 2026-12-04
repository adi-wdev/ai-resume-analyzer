from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from achievement_progress_repository import (
    create_progress_snapshot,
    get_candidate_progress_snapshots
)


@patch("achievement_progress_repository.SessionLocal")
def test_create_progress_snapshot_success(mock_session_local):

    db = MagicMock()
    mock_session_local.return_value = db
    db.execute.return_value.scalar_one_or_none.return_value = 1

    snapshot = create_progress_snapshot(
        candidate_id=1,
        average_achievement_score=75.5,
        dimension_averages={"specificity": 80},
        achievement_count=2,
        engine_version="1.3"
    )

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()

    assert snapshot.candidate_id == 1
    assert snapshot.average_achievement_score == 75.5


@patch("achievement_progress_repository.SessionLocal")
def test_create_progress_snapshot_candidate_not_found(mock_session_local):

    db = MagicMock()
    mock_session_local.return_value = db
    db.execute.return_value.scalar_one_or_none.return_value = None

    with pytest.raises(ValueError, match="Candidate not found"):
        create_progress_snapshot(
            candidate_id=999,
            average_achievement_score=75,
            dimension_averages={},
            achievement_count=1,
            engine_version="1.3"
        )

    db.rollback.assert_called_once()
    db.commit.assert_not_called()


@patch("achievement_progress_repository.SessionLocal")
def test_create_progress_snapshot_rolls_back_on_error(mock_session_local):

    db = MagicMock()
    mock_session_local.return_value = db
    db.execute.return_value.scalar_one_or_none.return_value = 1
    db.commit.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        create_progress_snapshot(
            candidate_id=1,
            average_achievement_score=75,
            dimension_averages={},
            achievement_count=1,
            engine_version="1.3"
        )

    db.rollback.assert_called_once()
    db.close.assert_called_once()


@patch("achievement_progress_repository.SessionLocal")
def test_get_candidate_progress_snapshots(mock_session_local):

    db = MagicMock()
    mock_session_local.return_value = db

    expected_snapshots = [
        MagicMock(
            candidate_id=1,
            average_achievement_score=60,
            dimension_averages={"specificity": 50},
            recorded_at=datetime.now(timezone.utc)
        )
    ]

    query = db.query.return_value
    query.filter.return_value.order_by.return_value.all.return_value = (
        expected_snapshots
    )

    result = get_candidate_progress_snapshots(1)

    assert result == expected_snapshots
    db.close.assert_called_once()