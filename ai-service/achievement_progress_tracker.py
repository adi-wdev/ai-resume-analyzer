"""
Career Achievement Progress Tracker

Tracks changes in achievement quality across historical
assessment snapshots.

Analyzes:
1. Overall achievement score progression
2. Dimension-level progression
3. Improving and declining areas
4. Progress trends

This module does not independently verify candidate claims.
"""


def _validate_snapshot(snapshot, index):

    if not isinstance(snapshot, dict):
        raise ValueError(
            f"Snapshot at index {index} must be a dictionary."
        )

    score = snapshot.get("average_achievement_score")

    if (
        score is not None
        and (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not 0 <= score <= 100
        )
    ):
        raise ValueError(
            f"Invalid achievement score in snapshot {index}."
        )

    dimensions = snapshot.get("dimension_averages", {})

    if not isinstance(dimensions, dict):
        raise ValueError(
            f"dimension_averages in snapshot {index} must be a dictionary."
        )

    for dimension, value in dimensions.items():

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not 0 <= value <= 100
        ):
            raise ValueError(
                f"Invalid score for dimension '{dimension}'."
            )


def track_achievement_progress(snapshots):
    """
    Analyze achievement progress across chronological snapshots.

    Args:
        snapshots (list[dict]):
            Each snapshot contains:
            - recorded_at
            - average_achievement_score
            - dimension_averages

    Snapshots must be supplied in chronological order.

    Returns:
        dict: Achievement progress report.
    """

    if not isinstance(snapshots, list):
        raise ValueError("snapshots must be a list.")

    for index, snapshot in enumerate(snapshots):
        _validate_snapshot(snapshot, index)

    valid_snapshots = [
        snapshot
        for snapshot in snapshots
        if snapshot.get("average_achievement_score") is not None
    ]

    if not valid_snapshots:

        return {
            "tracker_version": "1.0",
            "snapshot_count": len(snapshots),
            "progress_status": "INSUFFICIENT_DATA",
            "score_progress": None,
            "dimension_progress": {},
            "improving_dimensions": [],
            "declining_dimensions": [],
            "stable_dimensions": [],
            "insights": [
                "No valid achievement scores are available for comparison."
            ],
            "human_review_required": True,
            "independently_verified": False
        }

    if len(valid_snapshots) < 2:

        return {
            "tracker_version": "1.0",
            "snapshot_count": len(snapshots),
            "progress_status": "INSUFFICIENT_DATA",
            "score_progress": None,
            "dimension_progress": {},
            "improving_dimensions": [],
            "declining_dimensions": [],
            "stable_dimensions": [],
            "insights": [
                "At least two valid assessment snapshots are required "
                "to identify progress."
            ],
            "human_review_required": True,
            "independently_verified": False
        }

    first = valid_snapshots[0]
    latest = valid_snapshots[-1]

    initial_score = first["average_achievement_score"]
    latest_score = latest["average_achievement_score"]

    score_change = round(latest_score - initial_score, 2)

    if score_change > 2:
        progress_status = "IMPROVING"
    elif score_change < -2:
        progress_status = "DECLINING"
    else:
        progress_status = "STABLE"

    # --------------------------------------------------
    # Dimension progression
    # --------------------------------------------------

    initial_dimensions = first.get("dimension_averages", {})
    latest_dimensions = latest.get("dimension_averages", {})

    dimension_progress = {}

    improving_dimensions = []
    declining_dimensions = []
    stable_dimensions = []

    common_dimensions = (
        set(initial_dimensions) & set(latest_dimensions)
    )

    for dimension in sorted(common_dimensions):

        initial = initial_dimensions[dimension]
        current = latest_dimensions[dimension]

        change = round(current - initial, 2)

        dimension_progress[dimension] = {
            "initial_score": initial,
            "latest_score": current,
            "change": change
        }

        if change > 2:
            improving_dimensions.append(dimension)

        elif change < -2:
            declining_dimensions.append(dimension)

        else:
            stable_dimensions.append(dimension)

    # --------------------------------------------------
    # Progress insights
    # --------------------------------------------------

    insights = []

    if progress_status == "IMPROVING":
        insights.append(
            "Overall achievement quality has improved."
        )

    elif progress_status == "DECLINING":
        insights.append(
            "Overall achievement quality has declined."
        )

    else:
        insights.append(
            "Overall achievement quality has remained relatively stable."
        )

    if improving_dimensions:
        insights.append(
            "Improving areas: "
            + ", ".join(improving_dimensions)
            + "."
        )

    if declining_dimensions:
        insights.append(
            "Areas requiring attention: "
            + ", ".join(declining_dimensions)
            + "."
        )

    if not common_dimensions:
        insights.append(
            "No common dimensions were available for comparison."
        )

    return {
        "tracker_version": "1.0",
        "snapshot_count": len(snapshots),
        "progress_status": progress_status,
        "score_progress": {
            "initial_score": initial_score,
            "latest_score": latest_score,
            "change": score_change
        },
        "dimension_progress": dimension_progress,
        "improving_dimensions": improving_dimensions,
        "declining_dimensions": declining_dimensions,
        "stable_dimensions": stable_dimensions,
        "insights": insights,
        "human_review_required": True,
        "independently_verified": False
    }