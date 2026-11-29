from experience_extractor import parse_date_to_month
from datetime import date


def convert_to_month_index(year, month):
    return year * 12 + month - 1


def get_experience_period(start_date, end_date, reference_date=None):

    start = parse_date_to_month(start_date)

    if not start:
        return None

    if reference_date is None:
        reference_date = date.today()

    if not end_date or end_date.lower() in ["present", "current"]:
        end = (reference_date.year, reference_date.month)
    else:
        end = parse_date_to_month(end_date)

    if not end:
        return None

    start_year, start_month = start
    end_year, end_month = end

    if start_month is None or end_month is None:
        return None

    start_index = convert_to_month_index(start_year, start_month)
    end_index = convert_to_month_index(end_year, end_month)

    if end_index < start_index:
        return None

    return start_index, end_index


def calculate_total_experience(experiences, reference_date=None):

    periods = []

    insufficient_precision_records = 0
    invalid_records = 0

    for experience in experiences:

        start_date = experience.get("start_date")
        end_date = experience.get("end_date")

        start = parse_date_to_month(start_date)

        if not start:
            invalid_records += 1
            continue

        if not end_date or end_date.lower() in ["present", "current"]:

            reference = reference_date or date.today()
            end = (reference.year, reference.month)

        else:
            end = parse_date_to_month(end_date)

        if not end:
            invalid_records += 1
            continue

        # Handle year-only dates.
        if start[1] is None or end[1] is None:
            insufficient_precision_records += 1
            continue

        period = get_experience_period(
            start_date,
            end_date,
            reference_date
        )

        if period:
            periods.append(period)
        else:
            invalid_records += 1

    # Return safely if no valid records exist.
    if not periods:

        return {
            "total_months": 0,
            "total_years": 0.0,
            "overlapping_periods_merged": 0,
            "valid_experience_records": 0,
            "insufficient_precision_records": insufficient_precision_records,
            "invalid_records": invalid_records
        }

    # Sort employment periods.
    periods.sort()

    merged_periods = []
    overlapping_periods_merged = 0

    current_start, current_end = periods[0]

    for start, end in periods[1:]:

        if start <= current_end + 1:

            # Count genuine overlapping periods.
            if start <= current_end:
                overlapping_periods_merged += 1

            current_end = max(current_end, end)

        else:

            merged_periods.append(
                (current_start, current_end)
            )

            current_start = start
            current_end = end

    merged_periods.append(
        (current_start, current_end)
    )

    # Calculate total experience.
    total_months = sum(
        end - start + 1
        for start, end in merged_periods
    )

    return {
        "total_months": total_months,
        "total_years": round(total_months / 12, 2),
        "overlapping_periods_merged": overlapping_periods_merged,
        "valid_experience_records": len(periods),
        "insufficient_precision_records": insufficient_precision_records,
        "invalid_records": invalid_records
    }