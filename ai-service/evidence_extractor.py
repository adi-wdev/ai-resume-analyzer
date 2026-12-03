import re

from skill_extractor import SKILL_ALIASES


AI_CONTEXT_PATTERNS = [
    r"\bai development\b",
    r"\bai engineer(?:ing)?\b",
    r"\bai[- ]powered\b",
    r"\bai applications?\b",
    r"\bai models?\b",
    r"\bai systems?\b",
    r"\bai solutions?\b",
    r"\bai algorithms?\b",
    r"\bai tools?\b",
    r"\bai/ml\b",
    r"\bmachine learning\b",
    r"\bdeep learning\b",
    r"\bneural networks?\b",
    r"\bartificial intelligence\b",
]


def split_into_sentences(text):
    """
    Split resume text into individual sentences.

    Newlines and sentence-ending punctuation are used
    as boundaries.
    """

    segments = re.split(
        r"[\r\n]+|(?<=[.!?])\s+",
        text
    )

    return [
        segment.strip()
        for segment in segments
        if segment.strip()
    ]


def is_valid_alias_match(skill, alias, sentence):
    """
    Validate potentially ambiguous skill aliases.
    """

    if skill == "Artificial Intelligence" and alias.lower() == "ai":

        normalized_sentence = sentence.casefold()

        return any(
            re.search(pattern, normalized_sentence)
            for pattern in AI_CONTEXT_PATTERNS
        )

    return True


def find_skill_in_sentence(skill, aliases, sentence):

    for alias in aliases:

        if alias.lower() == "c":

            pattern = r"(?<!\w)c(?![\w+#])"

        else:

            pattern = (
                r"(?<!\w)"
                + re.escape(alias)
                + r"(?!\w)"
            )

        if re.search(pattern, sentence, re.IGNORECASE):

            if not is_valid_alias_match(
                skill,
                alias,
                sentence
            ):
                continue

            return True

    return False


def extract_skill_evidence(resume_text):

    if not isinstance(resume_text, str):
        return {}

    if not resume_text.strip():
        return {}

    sentences = split_into_sentences(resume_text)

    evidence = {}

    for skill, aliases in SKILL_ALIASES.items():

        matched_sentences = []

        for sentence in sentences:

            if find_skill_in_sentence(
                skill,
                aliases,
                sentence
            ):

                if sentence not in matched_sentences:

                    matched_sentences.append(sentence)

        if matched_sentences:

            evidence[skill] = matched_sentences[:3]

    return evidence