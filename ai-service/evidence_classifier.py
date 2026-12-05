import re


EVIDENCE_PATTERNS = {
    "negative": [
        r"\bno professional experience\b",
        r"\bno work experience\b",
        r"\bno project experience\b",
        r"\bno practical experience\b",
        r"\bno experience\b",
        r"\bnot experienced\b",
        r"\bnever used\b",
        r"\bunfamiliar with\b"
    ],

    "interest": [
        r"\binterested in\b",
        r"\bwant to learn\b",
        r"\baspiring to learn\b",
        r"\bpassionate about learning\b"
    ],

    "learning": [
        r"\blearning\b",
        r"\bcurrently studying\b",
        r"\bpursuing a course\b",
        r"\bcompleted a course\b",
        r"\btrained in\b"
    ],

    "leadership": [
        r"\bled a team\b",
        r"\bmanaged a team\b",
        r"\bsupervised developers\b",
        r"\bmentored developers\b",
        r"\bcoordinated a team\b",
        r"\bspearheaded\b",
        r"\bprovided technical leadership\b"
    ],

    "work_experience": [
        r"\bprofessional experience\b",
        r"\bworked as\b",
        r"\bemployed as\b",
        r"\bprofessional project\b",
        r"\bclient project\b"
    ],

    "project_experience": [
        r"\bdeveloped\b",
        r"\bbuilt\b",
        r"\bimplemented\b",
        r"\bcreated\b",
        r"\bdesigned\b",
        r"\bdeployed\b",
        r"\bengineered\b"
    ],

    "practical_exposure": [
        r"\bworked with\b",
        r"\bused\b",
        r"\butilized\b",
        r"\bapplied\b",
        r"\bmanaged databases\b",
        r"\bhandled\b"
    ],

    "coursework": [
        r"\bacademic coursework\b",
        r"\bcoursework\b",
        r"\buniversity assignment\b",
        r"\bcollege assignment\b"
    ]
}


SIGNAL_STRENGTH = {
    "negative": "negative",
    "interest": "low",
    "learning": "developing",
    "coursework": "academic",
    "project_experience": "practical",
    "practical_exposure": "practical",
    "work_experience": "professional",
    "leadership": "leadership",
    "mention": "unclear"
}


def classify_evidence_line(line):

    if not line or not line.strip():
        return {
            "evidence_type": "mention",
            "signal_strength": "unclear",
            "explanation": "No meaningful evidence was found."
        }

    normalized_line = line.lower()

    # Check negative statements first.
    for pattern in EVIDENCE_PATTERNS["negative"]:
        if re.search(pattern, normalized_line):
            return {
                "evidence_type": "negative",
                "signal_strength": "negative",
                "explanation": "The sentence indicates missing or absent experience."
            }

    # Check other evidence categories.
    priority_order = [
        "leadership",
        "work_experience",
        "project_experience",
        "practical_exposure",
        "coursework",
        "interest",
        "learning"
    ]

    for category in priority_order:
        for pattern in EVIDENCE_PATTERNS[category]:
            if re.search(pattern, normalized_line):
                return {
                    "evidence_type": category,
                    "signal_strength": SIGNAL_STRENGTH[category],
                    "explanation": (
                        f"The sentence contains language associated with "
                        f"{category.replace('_', ' ')}."
                    )
                }

    return {
        "evidence_type": "mention",
        "signal_strength": "unclear",
        "explanation": "The skill is mentioned, but the context is unclear."
    }


def classify_skill_evidence(evidence):

    classified_evidence = {}

    for skill, lines in evidence.items():

        classified_evidence[skill] = []

        for line in lines:

            classification = classify_evidence_line(line)

            classified_evidence[skill].append({
                "line": line,
                **classification
            })

    return classified_evidence