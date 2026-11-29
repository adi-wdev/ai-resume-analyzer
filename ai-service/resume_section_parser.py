import re


SECTION_PATTERNS = {
    "summary": [
        r"professional summary",
        r"career summary",
        r"profile summary",
        r"objective",
        r"career objective",
        r"about me"
    ],

    "education": [
        r"education",
        r"academic background",
        r"educational qualifications"
    ],

    "skills": [
        r"skills",
        r"technical skills",
        r"core competencies",
        r"technical competencies"
    ],

    "projects": [
        r"projects",
        r"personal projects",
        r"academic projects",
        r"key projects"
    ],

    "experience": [
        r"experience",
        r"work experience",
        r"professional experience",
        r"employment history",
        r"internship",
        r"internships"
    ],

    "certifications": [
        r"certifications",
        r"certificates",
        r"professional certifications"
    ],

    "achievements": [
        r"achievements",
        r"awards",
        r"accomplishments"
    ]
}


def detect_section(line):

    normalized_line = line.strip().lower()

    normalized_line = re.sub(
        r"[:\-]+$",
        "",
        normalized_line
    ).strip()

    for section, patterns in SECTION_PATTERNS.items():

        for pattern in patterns:

            if re.fullmatch(pattern, normalized_line):
                return section

    return None


def parse_resume_sections(resume_text):

    sections = {}
    current_section = "other"

    for line in resume_text.splitlines():

        cleaned_line = line.strip()

        if not cleaned_line:
            continue

        detected_section = detect_section(cleaned_line)

        if detected_section:
            current_section = detected_section

            sections.setdefault(current_section, [])
            continue

        sections.setdefault(current_section, [])
        sections[current_section].append(cleaned_line)

    return sections