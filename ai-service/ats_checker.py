import re
def has_section_heading(text, headings):

    for line in text.splitlines():

        heading = line.strip().lower()

        # Remove optional trailing colon
        heading = heading.rstrip(":")

        if heading in headings:
            return True

    return False
def analyze_resume_formatting(resume_text):

    formatting_issues = []
    suggestions = []

    lines = resume_text.splitlines()

    # 1. Detect excessive consecutive blank lines
    consecutive_blank_lines = 0
    excessive_blank_lines = False

    for line in lines:

        if not line.strip():
            consecutive_blank_lines += 1

            if consecutive_blank_lines >= 3:
                excessive_blank_lines = True
                break

        else:
            consecutive_blank_lines = 0

    if excessive_blank_lines:

        formatting_issues.append(
            "Excessive consecutive blank lines detected."
        )

        suggestions.append(
            "Reduce unnecessary blank lines to improve readability."
        )

    # 2. Detect unusually long lines
    long_lines = [
        line for line in lines
        if len(line) > 200
    ]

    if long_lines:

        formatting_issues.append(
            "Unusually long text lines detected."
        )

        suggestions.append(
            "Break lengthy text into shorter, readable bullet points."
        )

    # 3. Detect excessive special characters
    special_characters = re.findall(
        r"[^a-zA-Z0-9\s.,@%+()/:\-]",
        resume_text
    )

    total_characters = len(resume_text)

    if total_characters > 0:

        special_character_ratio = (
            len(special_characters) / total_characters
        )

        if special_character_ratio > 0.10:

            formatting_issues.append(
                "High proportion of unusual special characters detected."
            )

            suggestions.append(
                "Avoid unnecessary decorative symbols and unusual characters."
            )

    return {
        "formatting_issues": formatting_issues,
        "suggestions": suggestions,
        "total_issues": len(formatting_issues)
    }


def check_ats_compatibility(resume_text):

    # Assignment 1: Handle empty resume
    if not resume_text or not resume_text.strip():
        return {
            "message": "Resume text cannot be empty.",
            "ats_score": 0,
            "category": "Not Analyzed",
            "checks_passed": [],
            "total_checks_passed": 0,
            "score_breakdown": {},
            "formatting_analysis": {
                "formatting_issues": [],
                "suggestions": [],
                "total_issues": 0
            },
            "suggestions": [
                "Please provide your resume text for ATS analysis."
            ]
        }

    text = resume_text.lower()

    score = 0
    checks = []
    suggestions = []

    score_breakdown = {}

    # 1. Contact Information - 20 points

    email_pattern = (
        r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    )

    # Assignment 2: Support multiple Indian phone formats
    phone_pattern = (
        r"(?<!\d)(?:\+91[-.\s]?)?[6-9]\d{9}(?!\d)"
    )

    has_email = re.search(email_pattern, resume_text)
    has_phone = re.search(phone_pattern, resume_text)

    contact_score = 0

    # Award 10 points for a valid email
    if has_email:
        contact_score += 10
    else:
        suggestions.append("Add a valid email address.")

    # Award 10 points for a valid phone number
    if has_phone:
        contact_score += 10
    else:
        suggestions.append("Add a valid phone number.")

    # Update total ATS score
    score += contact_score

    score_breakdown["contact_information"] = contact_score

    if has_email and has_phone:
        checks.append("Email and phone number found.")
    else:
        checks.append("Contact information is incomplete.")

    # 2. Skills Section - 20 points

    if has_section_heading(
        resume_text,
        ["skills", "technical skills", "core skills", "key skills"]
    ):
        score += 20
        score_breakdown["skills"] = 20
        checks.append("Skills section found.")
    else:
        score_breakdown["skills"] = 0
        suggestions.append("Add a clearly labelled Skills section.")

    # 3. Education Section - 20 points

    if has_section_heading(
        resume_text,
        ["education", "academic background", "educational background"]
    ):
        score += 20
        score_breakdown["education"] = 20
        checks.append("Education section found.")
    else:
        score_breakdown["education"] = 0
        suggestions.append("Add an Education section.")

    # 4. Experience Section - 20 points

    has_experience = has_section_heading(
        resume_text,
        [
            "experience",
            "work experience",
            "professional experience",
            "internship",
            "internships"
        ]
    )

    if has_experience:
        score += 20
        score_breakdown["experience"] = 20
        checks.append("Experience section found.")
    else:
        score_breakdown["experience"] = 0
        suggestions.append(
            "Add an Experience or Internship section."
        )

    # 5. Projects Section - 10 points

    if has_section_heading(
        resume_text,
        ["project", "projects", "personal projects", "academic projects"]
    ):
        score += 10
        score_breakdown["projects"] = 10
        checks.append("Projects section found.")
    else:
        score_breakdown["projects"] = 0
        suggestions.append("Add a Projects section.")

    # 6. Action Words - 10 points

    action_words = [
        "developed",
        "implemented",
        "created",
        "designed",
        "improved",
        "managed",
        "built"
    ]

    has_action_words = any(
        re.search(r"\b" + re.escape(word) + r"\b", text)
        for word in action_words
    )

    if has_action_words:
        score += 10
        score_breakdown["action_words"] = 10
        checks.append("Action-oriented words found.")
    else:
        score_breakdown["action_words"] = 0
        suggestions.append(
            "Use action words such as developed, implemented and created."
        )

    # Assignment 3: Professional Summary Section

    has_summary = has_section_heading(
        resume_text,
        [
            "summary",
            "professional summary",
            "career summary",
            "profile",
            "professional profile"
        ]
    )

    if has_summary:
        checks.append("Professional summary section found.")
    else:
        suggestions.append(
            "Add a professional summary highlighting your "
            "experience, technical strengths and career goals."
        )

    # Calculate ATS category

    if score >= 80:
        category = "Excellent"
    elif score >= 60:
        category = "Good"
    elif score >= 40:
        category = "Moderate"
    else:
        category = "Needs Improvement"
    formatting_analysis = analyze_resume_formatting(resume_text)

    return {
        "message": "ATS compatibility check completed successfully.",
        "ats_score": score,
        "category": category,
        "checks_passed": checks,
        "total_checks_passed": len(checks),
        "score_breakdown": score_breakdown,
        "suggestions": suggestions,
        "formatting_analysis": formatting_analysis
    }