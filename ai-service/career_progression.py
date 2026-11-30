import re

from experience_extractor import parse_date_to_month


SENIORITY_LEVELS = {
    "intern": 0,
    "trainee": 0,
    "junior": 1,
    "associate": 1,
    "entry": 1,
    "engineer": 2,
    "developer": 2,
    "analyst": 2,
    "specialist": 2,
    "senior": 3,
    "lead": 4,
    "principal": 5,
    "manager": 5,
    "architect": 5,
    "director": 6,
    "head": 7,
    "vp": 8,
    "vice president": 8,
    "chief": 9
}


ROLE_FAMILIES = {
    "Software Development": [
        "developer", "software engineer", "programmer",
        "application engineer"
    ],
    "Data Science": [
        "data scientist", "data analyst", "data engineer",
        "machine learning"
    ],
    "Management": [
        "manager", "project manager", "product manager",
        "engineering manager"
    ],
    "Infrastructure": [
        "devops", "cloud engineer", "system administrator",
        "site reliability"
    ],
    "Design": [
        "designer", "ui", "ux"
    ],
    "Quality Assurance": [
        "qa", "quality assurance", "test engineer"
    ]
}


LEADERSHIP_SIGNALS = [
    "led a team",
    "managed a team",
    "mentored",
    "supervised",
    "team leadership",
    "technical leadership",
    "coordinated a team",
    "spearheaded"
]


def get_seniority_level(job_title):

    title = job_title.lower()

    detected_levels = []

    for keyword, level in SENIORITY_LEVELS.items():

        pattern = r"\b" + re.escape(keyword) + r"\b"

        if re.search(pattern, title):
            detected_levels.append(level)

    if detected_levels:
        return max(detected_levels)

    return None


def get_role_family(job_title):

    title = job_title.lower()

    for family, keywords in ROLE_FAMILIES.items():

        for keyword in keywords:

            if keyword in title:
                return family

    return "Other"


def has_leadership_signals(experience):

    text = " ".join(
        experience.get("responsibilities", []) +
        experience.get("achievements", [])
    ).lower()

    return any(
        signal in text
        for signal in LEADERSHIP_SIGNALS
    )


def build_career_progression(experiences):

    valid_experiences = []

    invalid_records = 0

    for experience in experiences:

        start_date = experience.get("start_date")

        parsed_date = parse_date_to_month(start_date)

        if not parsed_date or parsed_date[1] is None:
            invalid_records += 1
            continue

        valid_experiences.append(experience)

    valid_experiences.sort(
        key=lambda item: parse_date_to_month(
            item["start_date"]
        )
    )

    progression = []

    for index in range(1, len(valid_experiences)):

        previous = valid_experiences[index - 1]
        current = valid_experiences[index]

        previous_title = previous.get("job_title") or ""
        current_title = current.get("job_title") or ""

        previous_level = get_seniority_level(previous_title)
        current_level = get_seniority_level(current_title)

        previous_family = get_role_family(previous_title)
        current_family = get_role_family(current_title)

        signals = []

        if (
            previous_level is not None
            and current_level is not None
        ):

            if current_level > previous_level:
                signals.append("Seniority increase")

            elif current_level < previous_level:
                signals.append("Lower seniority title")

            else:
                signals.append("Similar seniority level")

        if previous_family != current_family:
            signals.append("Career domain transition")

        previous_leadership = has_leadership_signals(previous)
        current_leadership = has_leadership_signals(current)

        if current_leadership and not previous_leadership:
            signals.append("New leadership responsibility")

        progression.append({
            "from": {
                "job_title": previous_title,
                "company": previous.get("company")
            },
            "to": {
                "job_title": current_title,
                "company": current.get("company")
            },
            "seniority_change": (
                current_level - previous_level
                if previous_level is not None
                and current_level is not None
                else None
            ),
            "previous_role_family": previous_family,
            "current_role_family": current_family,
            "signals": signals
        })

    promotion_signals = sum(
        1 for item in progression
        if "Seniority increase" in item["signals"]
    )

    career_transitions = sum(
        1 for item in progression
        if "Career domain transition" in item["signals"]
    )

    leadership_growth = sum(
        1 for item in progression
        if "New leadership responsibility" in item["signals"]
    )

    return {
        "progression": progression,
        "summary": {
            "total_roles": len(valid_experiences),
            "total_transitions_analyzed": len(progression),
            "promotion_signals": promotion_signals,
            "career_domain_transitions": career_transitions,
            "leadership_growth_signals": leadership_growth,
            "invalid_records": invalid_records
        }
    }