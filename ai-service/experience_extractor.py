import re
from datetime import date, datetime
ACHIEVEMENT_PATTERN = re.compile(
    r"\b(improved|increased|decreased|reduced|"
    r"saved|boosted|achieved|delivered|optimized|"
    r"accelerated|streamlined|generated|"
    r"enhanced|cut)\b",
    re.IGNORECASE
)

METRIC_PATTERN = re.compile(
    r"""
    (?:
        \b\d+(?:\.\d+)?\s*%
        |
        \b\d+(?:\.\d+)?\s*(?:ms|milliseconds|seconds|minutes|hours|days)
        |
        \b\d+(?:,\d{3})*(?:\.\d+)?\s*
        (?:users|customers|clients|requests|projects|employees|records)
        |
        [$₹€]\s?\d+(?:,\d{3})*(?:\.\d+)?
    )
    """,
    re.IGNORECASE | re.VERBOSE
)

MONTH_PATTERN = (
    r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
    r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?"
)

DATE_TOKEN = (
    rf"(?:"
    rf"(?:{MONTH_PATTERN})[,]?\s*(?:19|20)\d{{2}}"
    rf"|\d{{1,2}}/(?:19|20)\d{{2}}"
    rf"|(?:19|20)\d{{2}}"
    rf")"
)

DATE_RANGE_PATTERN = re.compile(
    rf"\b({DATE_TOKEN})\s*(?:-|–|—|to)\s*"
    rf"(Present|Current|{DATE_TOKEN})\b",
    re.IGNORECASE
)


def extract_dates(text):

    match = DATE_RANGE_PATTERN.search(text)

    if not match:
        return None, None, None

    start_date = match.group(1)
    end_date = match.group(2)

    status = (
        "Current"
        if end_date.lower() in ["present", "current"]
        else "Completed"
    )

    return start_date, end_date, status

def parse_date_to_month(value):

    if not value:
        return None

    value = value.strip()

    # Format: June 2025
    try:
        parsed = datetime.strptime(value, "%B %Y")
        return parsed.year, parsed.month
    except ValueError:
        pass

    # Format: Jun 2025
    try:
        parsed = datetime.strptime(value, "%b %Y")
        return parsed.year, parsed.month
    except ValueError:
        pass

    # Format: 06/2025
    try:
        parsed = datetime.strptime(value, "%m/%Y")

        if not 1 <= parsed.month <= 12:
            return None

        return parsed.year, parsed.month

    except ValueError:
        pass

    # Year-only format: 2025
    if re.fullmatch(r"(?:19|20)\d{2}", value):
        return int(value), None

    return None


def calculate_experience_duration(start_date, end_date, reference_date=None):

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

    # Year-only dates: report approximate duration in years.
    if start_month is None or end_month is None:

        years = end_year - start_year

        return {
            "duration_months": None,
            "duration_years": years,
            "precision": "year"
        }

    months = (
        (end_year - start_year) * 12
        + end_month - start_month
    )

    if months < 0:
        return None

    return {
        "duration_months": months,
        "duration_years": round(months / 12, 2),
        "precision": "month"
    }

def extract_achievement_metrics(line):

    matches = METRIC_PATTERN.findall(line)

    return matches

def parse_experience_header(line):

    # Format: Software Engineer Intern | Google
    if "|" in line:

        parts = [part.strip() for part in line.split("|", 1)]

        if len(parts) == 2 and all(parts):
            return parts[0], parts[1]

    # Format: Software Engineer Intern at Google
    match = re.match(
        r"^(.+?)\s+at\s+(.+)$",
        line,
        re.IGNORECASE
    )

    if match:
        return match.group(1).strip(), match.group(2).strip()

    return None, None

def classify_experience_line(line):

    if ACHIEVEMENT_PATTERN.search(line):
        return "achievement"

    return "responsibility"

def extract_experience(resume_sections):

    lines = resume_sections.get("experience", [])

    experiences = []
    current_experience = None

    for line in lines:

        line = line.strip()

        if not line:
            continue

        role, company = parse_experience_header(line)

        if role and company:

            if current_experience:
                experiences.append(current_experience)

            current_experience = {
                "job_title": role,
                "company": company,
                "start_date": None,
                "end_date": None,
                "employment_status": None,
                "responsibilities": [],
                "achievements": [],
                "achievement_metrics": [],
                "source_text": line,
                "duration": None
            }

            continue

        if current_experience:

            current_experience["source_text"] += " " + line

            start_date, end_date, status = extract_dates(line)

            if start_date:
                current_experience["start_date"] = start_date
                current_experience["end_date"] = end_date
                current_experience["employment_status"] = status
                current_experience["duration"] = calculate_experience_duration(
                    start_date,
                    end_date
                )

            else:

                line_type = classify_experience_line(line)

                if line_type == "achievement":

                    current_experience["achievements"].append(line)

                    metrics = extract_achievement_metrics(line)

                    if metrics:
                        current_experience["achievement_metrics"].append({
                            "statement": line,
                            "metrics": metrics
                        })

                else:
                    current_experience["responsibilities"].append(line)

    if current_experience:
        experiences.append(current_experience)

    return experiences