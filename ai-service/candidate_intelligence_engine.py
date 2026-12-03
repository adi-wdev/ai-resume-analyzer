from collections import Counter

from candidate_profile_model import CandidateProfile


# ==========================================
# EVIDENCE DEFINITIONS
# ==========================================

POSITIVE_EVIDENCE = {
    "leadership",
    "professional",
    "practical",
    "academic",
    "developing",
}

PRACTICAL_EVIDENCE = {
    "leadership",
    "professional",
    "practical",
}

EVIDENCE_RANKING = {
    "leadership": 5,
    "professional": 4,
    "practical": 3,
    "academic": 2,
    "developing": 1,
    "low": 0,
    "unclear": 0,
    "negative": -1,
}

EVIDENCE_DESCRIPTIONS = {
    "leadership": "Leadership-related evidence was identified.",
    "professional": "Professional experience-related evidence was identified.",
    "practical": "Practical application-related evidence was identified.",
    "academic": "Academic or coursework-related evidence was identified.",
    "developing": "Learning or development-related evidence was identified.",
    "low": "Interest-related evidence was identified.",
    "unclear": "The skill is mentioned, but its context is unclear.",
    "negative": "The resume contains a statement indicating missing experience.",
}


# ==========================================
# SKILL INTELLIGENCE
# ==========================================

def analyze_skill_intelligence(skill):

    evidence_items = skill.evidence

    if not evidence_items:

        return {
            "skill": skill.name,
            "evidence_count": 0,
            "positive_evidence_count": 0,
            "negative_evidence_count": 0,
            "has_mixed_evidence": False,
            "evidence_distribution": {},
            "strongest_evidence": None,
            "evidence_assessment": "no_evidence",
            "insights": [
                "The skill was detected, but no supporting sentence was extracted."
            ],
            "limitations": [
                "CareerIQ cannot assess the candidate's experience with this skill."
            ],
        }

    distribution = Counter(
        item.signal_strength or "unclear"
        for item in evidence_items
    )

    positive_count = sum(
        distribution[signal]
        for signal in POSITIVE_EVIDENCE
    )

    negative_count = distribution["negative"]

    has_mixed_evidence = (
        positive_count > 0 and negative_count > 0
    )

    strongest_evidence = max(
        distribution,
        key=lambda signal: EVIDENCE_RANKING.get(signal, 0),
    )

    if strongest_evidence == "negative":
        assessment = "negative_evidence_only"

    elif strongest_evidence in {"unclear", "low"}:
        assessment = "weak_context"

    elif strongest_evidence == "developing":
        assessment = "learning_evidence"

    elif strongest_evidence == "academic":
        assessment = "academic_evidence"

    elif strongest_evidence == "practical":
        assessment = "practical_evidence"

    elif strongest_evidence == "professional":
        assessment = "professional_evidence"

    elif strongest_evidence == "leadership":
        assessment = "leadership_evidence"

    else:
        assessment = "unclassified_evidence"

    insights = [
        EVIDENCE_DESCRIPTIONS.get(
            signal,
            "Unclassified evidence was identified.",
        )
        for signal in distribution
    ]

    if has_mixed_evidence:
        insights.append(
            "Both positive supporting evidence and negative "
            "experience-related statements were identified."
        )

    limitations = [
        "Evidence classification is heuristic.",
        "Resume statements have not been independently verified.",
        "Evidence strength does not establish technical proficiency.",
    ]

    if has_mixed_evidence:
        limitations.append(
            "Conflicting evidence should be reviewed in context."
        )

    return {
        "skill": skill.name,
        "evidence_count": len(evidence_items),
        "positive_evidence_count": positive_count,
        "negative_evidence_count": negative_count,
        "has_mixed_evidence": has_mixed_evidence,
        "evidence_distribution": dict(distribution),
        "strongest_evidence": strongest_evidence,
        "evidence_assessment": assessment,
        "insights": insights,
        "limitations": limitations,
    }


# ==========================================
# CANDIDATE STRENGTH ANALYSIS
# ==========================================

def identify_candidate_strengths(skill_analyses):

    strengths = []

    for analysis in skill_analyses:

        practical_count = sum(
            analysis["evidence_distribution"].get(signal, 0)
            for signal in PRACTICAL_EVIDENCE
        )

        if practical_count == 0:
            continue

        strengths.append({
            "skill": analysis["skill"],
            "evidence_category": analysis["strongest_evidence"],
            "supporting_evidence_count": practical_count,
            "description": (
                f"{analysis['skill']} has practical or "
                "experience-related evidence in the resume."
            ),
            "verification_status": "not_independently_verified",
            "has_mixed_evidence": analysis["has_mixed_evidence"],
        })

    return strengths


# ==========================================
# EVIDENCE GAP ANALYSIS
# ==========================================

def identify_evidence_gaps(skill_analyses):

    gaps = []

    for analysis in skill_analyses:

        assessment = analysis["evidence_assessment"]

        if assessment in {
            "no_evidence",
            "weak_context",
            "negative_evidence_only",
            "learning_evidence",
        }:

            gaps.append({
                "skill": analysis["skill"],
                "gap_type": assessment,
                "description": (
                    f"More meaningful supporting evidence "
                    f"is needed for {analysis['skill']}."
                ),
            })

        elif analysis["has_mixed_evidence"]:

            gaps.append({
                "skill": analysis["skill"],
                "gap_type": "mixed_evidence",
                "description": (
                    f"Positive and negative evidence for "
                    f"{analysis['skill']} should be reviewed."
                ),
            })

    return gaps


# ==========================================
# PROFILE COVERAGE
# ==========================================

def calculate_percentage(count, total):

    if total == 0:
        return None

    return round(count / total * 100, 2)


def calculate_profile_coverage(profile):

    total_skills = len(profile.skills)

    if total_skills == 0:

        return {
            "total_skills": 0,
            "skills_with_evidence": 0,
            "skills_without_evidence": 0,
            "coverage_percentage": None,
            "detection_coverage": {
                "skills_with_mentions": 0,
                "percentage": None,
            },
            "meaningful_evidence_coverage": {
                "skills_with_evidence": 0,
                "percentage": None,
            },
            "practical_evidence_coverage": {
                "skills_with_practical_evidence": 0,
                "percentage": None,
            },
            "interpretation": "No skills were detected.",
        }

    skills_with_mentions = 0
    skills_with_meaningful_evidence = 0
    skills_with_practical_evidence = 0

    for skill in profile.skills:

        signals = {
            item.signal_strength or "unclear"
            for item in skill.evidence
        }

        if skill.evidence:
            skills_with_mentions += 1

        if signals.intersection(POSITIVE_EVIDENCE):
            skills_with_meaningful_evidence += 1

        if signals.intersection(PRACTICAL_EVIDENCE):
            skills_with_practical_evidence += 1

    skills_without_evidence = (
        total_skills - skills_with_mentions
    )

    coverage_percentage = calculate_percentage(
        skills_with_mentions,
        total_skills,
    )

    return {
        "total_skills": total_skills,

        # Legacy fields retained for compatibility.
        "skills_with_evidence": skills_with_mentions,
        "skills_without_evidence": skills_without_evidence,
        "coverage_percentage": coverage_percentage,

        "detection_coverage": {
            "skills_with_mentions": skills_with_mentions,
            "percentage": coverage_percentage,
        },

        "meaningful_evidence_coverage": {
            "skills_with_evidence": skills_with_meaningful_evidence,
            "percentage": calculate_percentage(
                skills_with_meaningful_evidence,
                total_skills,
            ),
        },

        "practical_evidence_coverage": {
            "skills_with_practical_evidence": skills_with_practical_evidence,
            "percentage": calculate_percentage(
                skills_with_practical_evidence,
                total_skills,
            ),
        },

        "interpretation": (
            "Detection coverage measures extracted skill mentions. "
            "Meaningful evidence coverage measures skills with "
            "positive supporting context. Practical evidence coverage "
            "measures skills with practical, professional or leadership "
            "evidence. None of these measurements establishes proficiency."
        ),
    }


# ==========================================
# MAIN INTELLIGENCE ENGINE
# ==========================================

def generate_candidate_intelligence(profile):

    if not isinstance(profile, CandidateProfile):

        raise TypeError(
            "Expected a CandidateProfile instance."
        )

    skill_analyses = [
        analyze_skill_intelligence(skill)
        for skill in profile.skills
    ]

    strengths = identify_candidate_strengths(
        skill_analyses
    )

    evidence_gaps = identify_evidence_gaps(
        skill_analyses
    )

    coverage = calculate_profile_coverage(
        profile
    )

    return {
        "profile_id": profile.profile_id,
        "engine_version": "2.0",
        "skill_intelligence": skill_analyses,
        "candidate_strengths": strengths,
        "evidence_gaps": evidence_gaps,
        "profile_coverage": coverage,
        "assessment_limitations": [
            "All evidence classifications are heuristic.",
            "Resume statements are not independently verified.",
            "Detected skills do not establish proficiency.",
            "Evidence coverage does not represent candidate quality.",
            "Mixed evidence may require human review.",
        ],
    }