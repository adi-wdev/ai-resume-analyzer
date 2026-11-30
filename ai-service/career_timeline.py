from experience_calculator import get_experience_period
from experience_extractor import parse_date_to_month


def month_index_to_date(month_index):
    year = month_index // 12
    month = month_index % 12 + 1
    return f"{year}-{month:02d}"


def build_career_timeline(
    experiences,
    reference_date=None,
    gap_threshold_months=1
):
    if not isinstance(gap_threshold_months, int) or gap_threshold_months < 1:
        raise ValueError("gap_threshold_months must be a positive integer.")

    timeline = []
    invalid_records = 0
    insufficient_precision_records = 0

    for experience in experiences:

        start_date = experience.get("start_date")
        end_date = experience.get("end_date")

        start = parse_date_to_month(start_date)

        if not start:
            invalid_records += 1
            continue

        if start[1] is None:
            insufficient_precision_records += 1
            continue

        if end_date and end_date.lower() not in ["present", "current"]:
            end = parse_date_to_month(end_date)

            if not end:
                invalid_records += 1
                continue

            if end[1] is None:
                insufficient_precision_records += 1
                continue

        period = get_experience_period(
            start_date,
            end_date,
            reference_date
        )

        if not period:
            invalid_records += 1
            continue

        start_index, end_index = period

        timeline.append({
            "job_title": experience.get("job_title"),
            "company": experience.get("company"),
            "start_date": start_date,
            "end_date": end_date,
            "start_index": start_index,
            "end_index": end_index
        })

    timeline.sort(key=lambda item: item["start_index"])

    employment_gaps = []
    overlaps = []
    active_jobs = []

    for current_job in timeline:

        current_start = current_job["start_index"]
        current_end = current_job["end_index"]

        # Remove jobs that ended before the current job started.
        active_jobs = [
            job for job in active_jobs
            if job["end_index"] >= current_start
        ]

        # Compare against every currently overlapping job.
        for previous_job in active_jobs:
            overlap_months = (
                min(previous_job["end_index"], current_end)
                - current_start + 1
            )

            overlaps.append({
                "company_1": previous_job["company"],
                "company_2": current_job["company"],
                "overlap_months": overlap_months
            })

        active_jobs.append(current_job)

    # Detect gaps using the combined coverage of previous jobs.
    if timeline:
        previous_end = timeline[0]["end_index"]
        previous_job = timeline[0]

        for current_job in timeline[1:]:

            current_start = current_job["start_index"]

            if current_start > previous_end + 1:

                gap_months = current_start - previous_end - 1

                if gap_months >= gap_threshold_months:
                    employment_gaps.append({
                        "after_company": previous_job["company"],
                        "before_company": current_job["company"],
                        "gap_start": month_index_to_date(previous_end + 1),
                        "gap_end": month_index_to_date(current_start - 1),
                        "gap_months": gap_months
                    })

            if current_job["end_index"] > previous_end:
                previous_end = current_job["end_index"]
                previous_job = current_job

    cleaned_timeline = [
        {
            "job_title": job["job_title"],
            "company": job["company"],
            "start_date": job["start_date"],
            "end_date": job["end_date"]
        }
        for job in timeline
    ]

    return {
        "timeline": cleaned_timeline,
        "employment_gaps": employment_gaps,
        "overlaps": overlaps,
        "summary": {
            "total_jobs": len(timeline),
            "total_gaps": len(employment_gaps),
            "total_overlaps": len(overlaps),
            "invalid_records": invalid_records,
            "insufficient_precision_records": insufficient_precision_records
        }
    }