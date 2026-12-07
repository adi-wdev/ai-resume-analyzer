"""
CareerIQ Unified Career Intelligence Engine

Connects existing CareerIQ intelligence systems into
one unified, role-specific candidate assessment.

Engine Version: 1.0

This module orchestrates existing engines.
It does not independently verify candidate claims.
"""

from candidate_profile import generate_candidate_profile
from candidate_profile_builder import build_candidate_profile

from candidate_intelligence_engine import (
    generate_candidate_intelligence
)

from career_readiness_engine import (
    assess_career_readiness
)

from career_recommender import ROLE_PROFILES

from skill_gap_analyzer import analyze_skill_gaps

from learning_recommender import generate_learning_roadmap

from achievement_intelligence_engine import (
    run_achievement_intelligence
)


ENGINE_NAME = "CareerIQ Unified Career Intelligence"
ENGINE_VERSION = "1.0"


ACCURACY_NOTICE = (
    "This assessment is based on information extracted from "
    "the supplied resume and optional candidate-provided facts. "
    "Resume statements and achievements are not independently "
    "verified. Detected skills do not establish proficiency. "
    "Human review is required. Readiness scores are not hiring "
    "probabilities or guarantees of job readiness."
)


# ==================================================
# INPUT VALIDATION
# ==================================================

def validate_inputs(
    resume_text,
    target_role,
    candidate_name=None,
    achievements=None,
    candidate_facts=None
):

    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError(
            "resume_text must be a non-empty string."
        )

    if not isinstance(target_role, str):
        raise ValueError(
            "target_role must be a string."
        )

    if target_role not in ROLE_PROFILES:
        supported_roles = ", ".join(ROLE_PROFILES)

        raise ValueError(
            f"Unsupported target_role. "
            f"Choose one of: {supported_roles}."
        )

    if (
        candidate_name is not None
        and not isinstance(candidate_name, str)
    ):
        raise ValueError(
            "candidate_name must be a string or None."
        )

    if achievements is not None:

        if not isinstance(achievements, list):
            raise ValueError(
                "achievements must be a list or None."
            )

        if any(
            not isinstance(item, str) or not item.strip()
            for item in achievements
        ):
            raise ValueError(
                "Every achievement must be a non-empty string."
            )

    if (
        candidate_facts is not None
        and not isinstance(candidate_facts, dict)
    ):
        raise ValueError(
            "candidate_facts must be a dictionary or None."
        )


# ==================================================
# INTELLIGENCE SUMMARY
# ==================================================

def generate_intelligence_summary(
    career_readiness,
    skill_gap_analysis,
    achievement_intelligence
):

    prioritized_actions = []

    # Career readiness recommendations
    for item in career_readiness.get("next_actions", []):

        prioritized_actions.append({
            "source": "career_readiness",
            "priority": str(
                item.get("priority", "medium")
            ).strip().lower(),
            "action": item.get("action"),
            "skills": item.get("skills", [])
        })

    # Skill gap recommendations
    for gap in skill_gap_analysis.get("skill_gaps", []):

        priority_category = gap.get(
            "priority_category",
            "Medium"
        )

        priority = (
            "high"
            if priority_category in {"Critical", "High"}
            else "medium"
        )

        prioritized_actions.append({
            "source": "skill_gap_analysis",
            "priority": priority,
            "action": (
                f"Develop {gap.get('skill')} "
                f"for the target role."
            ),
            "skills": [gap.get("skill")]
        })

    # Achievement improvement recommendations
    improvement_priorities = (
        achievement_intelligence
        .get("improvement_priorities", {})
        .get("recommendations", [])
    )

    for item in improvement_priorities:

        prioritized_actions.append({
            "source": "achievement_intelligence",
            "priority": item.get(
                "priority", "MEDIUM"
            ).lower(),
            "action": (
                item.get("description")
                or item.get("title")
            ),
            "skills": []
        })

    priority_order = {
        "high": 0,
        "medium": 1,
        "low": 2
    }

    prioritized_actions.sort(
        key=lambda item: priority_order.get(
            item["priority"], 3
        )
    )

    components = career_readiness.get(
        "components", {}
    )

    key_observations = [
        components.get(
            "required_skill_coverage", {}
        ).get("explanation", ""),

        components.get(
            "supporting_evidence", {}
        ).get("explanation", ""),

        (
            f"{skill_gap_analysis.get('total_skill_gaps', 0)} "
            "target-role skill gaps identified."
        ),

        (
            f"{achievement_intelligence.get('achievement_count', 0)} "
            "achievement statements assessed."
        )
    ]

    return {
        "target_role": career_readiness.get("target_role"),

        "readiness_score": career_readiness.get(
            "readiness_score"
        ),

        "readiness_category": career_readiness.get(
            "readiness_category"
        ),

        "key_observations": key_observations,

        "prioritized_actions": prioritized_actions,

        "interpretation": (
            "The readiness score summarizes extracted resume "
            "alignment using the existing CareerIQ assessment "
            "model. Review the component evidence and extraction "
            "diagnostics before acting."
        )
    }


# ==================================================
# MAIN UNIFIED INTELLIGENCE ENGINE
# ==================================================

def generate_unified_career_intelligence(
    resume_text,
    target_role,
    candidate_name=None,
    achievements=None,
    candidate_facts=None
):
    """
    Generate a unified CareerIQ intelligence assessment.

    Args:
        resume_text (str):
            Complete resume text.

        target_role (str):
            Supported target career role.

        candidate_name (str, optional):
            Candidate name.

        achievements (list[str], optional):
            Achievement statements.

        candidate_facts (dict, optional):
            Candidate-provided achievement facts.

    Returns:
        dict:
            Unified CareerIQ intelligence report.
    """

    # --------------------------------------------------
    # 1. Validate inputs
    # --------------------------------------------------

    validate_inputs(
        resume_text,
        target_role,
        candidate_name,
        achievements,
        candidate_facts
    )

    # --------------------------------------------------
    # 2. Generate legacy candidate profile
    # --------------------------------------------------

    legacy_profile = generate_candidate_profile(
        resume_text,
        target_role=target_role
    )

    # --------------------------------------------------
    # 3. Generate structured candidate profile
    # --------------------------------------------------

    structured_profile = build_candidate_profile(
        resume_text,
        candidate_name=candidate_name,
        target_roles=[target_role]
    )

    # --------------------------------------------------
    # 4. Candidate Intelligence
    # --------------------------------------------------

    candidate_intelligence = generate_candidate_intelligence(
        structured_profile
    )

    # --------------------------------------------------
    # 5. Career Readiness
    # --------------------------------------------------

    career_readiness = assess_career_readiness(
        legacy_profile,
        target_role
    )

    # --------------------------------------------------
    # 6. Skill Gap Analysis
    # --------------------------------------------------

    skill_gap_analysis = analyze_skill_gaps(
        legacy_profile,
        target_role
    )

    # --------------------------------------------------
    # 7. Career Development Roadmap
    # --------------------------------------------------

    candidate_skills = (
        legacy_profile.get("skills", {})
        .get("technical", [])
    )

    missing_skills = [
        item["skill"]
        for item in skill_gap_analysis.get(
            "skill_gaps", []
        )
    ]

    career_development_plan = generate_learning_roadmap(
        missing_skills,
        candidate_skills
    )

    # --------------------------------------------------
    # 8. Achievement Intelligence
    # --------------------------------------------------

    if achievements is None:

        achievements = (
            legacy_profile.get(
                "achievement_quality", {}
            ).get("analyzed_statements", [])
        )

    achievement_intelligence = run_achievement_intelligence(
        achievements=achievements,
        resume_text=resume_text,
        candidate_facts=candidate_facts
    )

    # --------------------------------------------------
    # 9. Candidate Overview
    # --------------------------------------------------

    candidate_overview = {

        "candidate_name": candidate_name,

        "target_role": target_role,

        "detected_skill_count": len(candidate_skills),

        "project_count": len(
            legacy_profile.get("projects", []) or []
        ),

        "professional_experience_count": len(
            legacy_profile.get(
                "professional_experience", {}
            ).get("records", []) or []
        ),

        "profile_id": structured_profile.profile_id
    }

    # --------------------------------------------------
    # 10. Unified Intelligence Summary
    # --------------------------------------------------

    intelligence_summary = generate_intelligence_summary(
        career_readiness,
        skill_gap_analysis,
        achievement_intelligence
    )

    # --------------------------------------------------
    # 11. Trust and Reliability
    # --------------------------------------------------

    trust_and_reliability = {

        "independently_verified": False,

        "human_review_required": True,

        "accuracy_notice": ACCURACY_NOTICE,

        "limitations": [

            "All component engines use heuristic extraction "
            "or assessment.",

            "Resume statements and candidate-provided facts "
            "are not independently verified.",

            "Detected skills do not establish proficiency.",

            "Missing or unrecognized resume information is not "
            "proof that a candidate lacks the underlying experience.",

            "The readiness score is not a hiring probability "
            "or guarantee of job readiness."
        ]
    }

    # --------------------------------------------------
    # 12. Final Unified Report
    # --------------------------------------------------

    return {

        "engine": ENGINE_NAME,

        "engine_version": ENGINE_VERSION,

        "candidate_overview": candidate_overview,

        "candidate_intelligence": candidate_intelligence,

        "career_readiness": career_readiness,

        "skill_gap_analysis": skill_gap_analysis,

        "achievement_intelligence": achievement_intelligence,

        "career_development_plan": career_development_plan,

        "intelligence_summary": intelligence_summary,

        "trust_and_reliability": trust_and_reliability
    }