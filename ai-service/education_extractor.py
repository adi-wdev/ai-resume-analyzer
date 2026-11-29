import re


DEGREE_PATTERNS = [
    r"\bB\.?\s*Tech\b",
    r"\bM\.?\s*Tech\b",
    r"\bB\.?\s*E\b",
    r"\bM\.?\s*E\b",
    r"\bB\.?\s*Sc\b",
    r"\bM\.?\s*Sc\b",
    r"\bB\.?\s*CA\b",
    r"\bM\.?\s*CA\b",
    r"\bMBA\b",
    r"\bPh\.?\s*D\b",
    r"\bBachelor(?:'s)?(?:\s+of|\s+in)?\b",
    r"\bMaster(?:'s)?(?:\s+of|\s+in)?\b",
    r"\bClass\s+(?:X|XII|10|12)\b"
]


FIELD_PATTERNS = [
    "computer science and engineering",
    "computer science",
    "information technology",
    "software engineering",
    "electrical engineering",
    "mechanical engineering",
    "electronics and communication",
    "artificial intelligence",
    "data science",
    "business administration"
]


def find_degree(text):
    for pattern in DEGREE_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group()

    return None


def find_field(text):
    for field in FIELD_PATTERNS:
        if re.search(
            r"\b" + re.escape(field) + r"\b",
            text,
            re.IGNORECASE
        ):
            return field.title()

    return None


def find_years(text):

    range_match = re.search(
        r"\b((?:19|20)\d{2})\s*(?:-|–|—|to)\s*((?:19|20)\d{2})\b",
        text,
        re.IGNORECASE
    )

    if range_match:
        return range_match.group(1), range_match.group(2)

    single_match = re.search(r"\b(?:19|20)\d{2}\b", text)

    if single_match:
        return None, single_match.group()

    return None, None


def extract_education(resume_sections):

    lines = resume_sections.get("education", [])

    records = []
    current_record = None
    pending_lines = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        degree = find_degree(line)

        if degree:

            if current_record:
                records.append(current_record)

            start_year, end_year = find_years(line)

            current_record = {
                "degree": degree,
                "field_of_study": find_field(line),
                "institution": None,
                "start_year": start_year,
                "end_year": end_year,
                "graduation_year": end_year,
                "source_text": line
            }

            if pending_lines:
                current_record["institution"] = pending_lines[-1]

            pending_lines = []

        elif current_record:

            current_record["source_text"] += " " + line

            if not current_record["field_of_study"]:
                current_record["field_of_study"] = find_field(line)

            start_year, end_year = find_years(line)

            if start_year and end_year:
                current_record["start_year"] = start_year
                current_record["end_year"] = end_year
                current_record["graduation_year"] = end_year

            elif end_year and not current_record["graduation_year"]:
                current_record["end_year"] = end_year
                current_record["graduation_year"] = end_year

        else:
            pending_lines.append(line)

    if current_record:
        records.append(current_record)

    return records