"""
CareerIQ Unified Career Intelligence Engine

Connects existing CareerIQ intelligence systems into
one unified, role-specific candidate assessment.

Engine Version: 1.1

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
ENGINE_VERSION = "1.1"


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
# RECOMMENDATION INTELLIGENCE
# ==================================================

PRIORITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
    "optional": 4
}

PRIORITY_SCORE_VALUES = {
    "critical": 100,
    "high": 80,
    "medium": 60,
    "low": 40,
    "optional": 20
}


def calculate_recommendation_priority(recommendation):
    """
    Calculate an explainable recommendation priority score.

    Components:
    - Existing priority: 50%
    - Skill importance: 30%
    - Multi-engine support: 20%

    Returns a score between 0 and 100 with a component breakdown.
    """

    # ----------------------------------------------
    # 1. Existing priority component
    # ----------------------------------------------

    priority = normalize_priority(
        recommendation.get("priority")
    )

    priority_score = PRIORITY_SCORE_VALUES[priority]

    # ----------------------------------------------
    # 2. Skill importance component
    # ----------------------------------------------

    original_details = recommendation.get(
        "original_details", []
    )

    if isinstance(original_details, dict):
        original_details = [original_details]

    skill_priorities = []

    for detail in original_details:

        if not isinstance(detail, dict):
            continue

        value = detail.get("priority")

        # Skill-gap priority is numeric in the existing engine.
        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
        ):
            skill_priorities.append(
                max(0, min(10, value))
            )

    if skill_priorities:

        skill_importance_score = (
            max(skill_priorities) * 10
        )

    else:
        # Neutral default when no numeric skill priority exists.
        skill_importance_score = 50

    # ----------------------------------------------
    # 3. Multi-engine support component
    # ----------------------------------------------

    sources = recommendation.get("sources", [])

    if not isinstance(sources, list):
        sources = []

    unique_sources = set(
        source
        for source in sources
        if isinstance(source, str) and source.strip()
    )

    source_count = len(unique_sources)

    if source_count <= 1:
        corroboration_score = 40
    elif source_count == 2:
        corroboration_score = 70
    else:
        corroboration_score = 100

    # ----------------------------------------------
    # 4. Weighted score
    # ----------------------------------------------

    weighted_score = (
        priority_score * 0.50
        + skill_importance_score * 0.30
        + corroboration_score * 0.20
    )

    final_score = round(
        max(0, min(100, weighted_score)),
        2
    )

    return {
        "score": final_score,

        "components": {
            "existing_priority": {
                "score": priority_score,
                "weight": 0.50
            },

            "skill_importance": {
                "score": skill_importance_score,
                "weight": 0.30
            },

            "multi_engine_support": {
                "score": corroboration_score,
                "weight": 0.20
            }
        },

        "source_count": source_count,

        "formula": (
            "(Existing priority × 0.50) + "
            "(Skill importance × 0.30) + "
            "(Multi-engine support × 0.20)"
        ),

        "interpretation": (
            "Heuristic prioritization score based on source "
            "priority, associated skill importance, and the "
            "number of distinct recommendation sources."
        )
    }

def normalize_priority(priority):

    if not isinstance(priority, str):
        return "medium"

    normalized = priority.strip().lower()

    if normalized in PRIORITY_ORDER:
        return normalized

    return "medium"


def normalize_skill_list(skills):

    if not isinstance(skills, list):
        return []

    result = []
    seen = set()

    for skill in skills:

        if not isinstance(skill, str):
            continue

        cleaned = skill.strip()

        if not cleaned:
            continue

        key = cleaned.casefold()

        if key not in seen:
            seen.add(key)
            result.append(cleaned)

    return result


def normalize_action_text(action):

    if not isinstance(action, str):
        return ""

    return " ".join(action.casefold().split())


def recommendation_key(action, skills):

    """
    Create a stable key for identifying overlapping recommendations.

    Skill-based recommendations are grouped by their normalized
    skill names. Other recommendations use normalized action text.
    """

    normalized_skills = sorted(
        skill.casefold()
        for skill in normalize_skill_list(skills)
    )

    if normalized_skills:
        return ("skills", tuple(normalized_skills))

    return (
        "action",
        normalize_action_text(action)
    )


def collect_recommendations(
    career_readiness,
    skill_gap_analysis,
    achievement_intelligence
):

    recommendations = []

    # ----------------------------------------------
    # Career readiness recommendations
    # ----------------------------------------------

    for item in career_readiness.get("next_actions", []):

        if not isinstance(item, dict):
            continue

        action = item.get("action")

        if not isinstance(action, str) or not action.strip():
            continue

        recommendations.append({
            "source": "career_readiness",
            "priority": normalize_priority(
                item.get("priority")
            ),
            "action": action.strip(),
            "skills": normalize_skill_list(
                item.get("skills", [])
            ),
            "original_details": dict(item)
        })

    # ----------------------------------------------
    # Skill gap recommendations
    # ----------------------------------------------

    for gap in skill_gap_analysis.get("skill_gaps", []):

        if not isinstance(gap, dict):
            continue

        skill = gap.get("skill")

        if not isinstance(skill, str) or not skill.strip():
            continue

        priority_category = str(
            gap.get("priority_category", "Medium")
        ).strip().lower()

        if priority_category == "critical":
            priority = "critical"
        elif priority_category == "high":
            priority = "high"
        elif priority_category == "low":
            priority = "low"
        else:
            priority = "medium"

        recommendations.append({
            "source": "skill_gap_analysis",
            "priority": priority,
            "action": (
                f"Develop {skill.strip()} for the target role."
            ),
            "skills": [skill.strip()],
            "original_details": dict(gap)
        })

    # ----------------------------------------------
    # Achievement improvement recommendations
    # ----------------------------------------------

    improvement_priorities = (
        achievement_intelligence
        .get("improvement_priorities", {})
        .get("recommendations", [])
    )

    for item in improvement_priorities:

        if not isinstance(item, dict):
            continue

        action = (
            item.get("description")
            or item.get("title")
        )

        if not isinstance(action, str) or not action.strip():
            continue

        recommendations.append({
            "source": "achievement_intelligence",
            "priority": normalize_priority(
                item.get("priority", "medium")
            ),
            "action": action.strip(),
            "skills": [],
            "original_details": dict(item)
        })

    return recommendations


def deduplicate_recommendations(recommendations):

    """
    Merge recommendations that refer to the same skills or
    contain identical normalized action text.

    Different recommendations are preserved even if they
    originate from the same intelligence engine.
    """

    grouped = {}

    for recommendation in recommendations:

        if not isinstance(recommendation, dict):
            continue

        action = recommendation.get("action", "")

        if not isinstance(action, str) or not action.strip():
            continue
        skills = recommendation.get("skills", [])

        key = recommendation_key(action, skills)

        if key not in grouped:

            grouped[key] = {
                "action": action,
                "priority": normalize_priority(
                    recommendation.get("priority")
                ),
                "skills": normalize_skill_list(skills),
                "sources": [
                    recommendation.get("source", "unknown")
                ],
                "original_details": [
                    recommendation.get("original_details", {})
                ],
                "merged_recommendation_count": 1
            }

            continue

        existing = grouped[key]

        incoming_priority = normalize_priority(
            recommendation.get("priority")
        )

        # Keep the strongest priority.
        if (
            PRIORITY_ORDER[incoming_priority]
            < PRIORITY_ORDER[existing["priority"]]
        ):
            existing["priority"] = incoming_priority

        # Merge related skills.
        existing["skills"] = normalize_skill_list(
            existing["skills"] + normalize_skill_list(skills)
        )

        # Merge recommendation sources.
        source = recommendation.get("source", "unknown")

        if source not in existing["sources"]:
            existing["sources"].append(source)

        existing["original_details"].append(
            recommendation.get("original_details", {})
        )

        existing["merged_recommendation_count"] += 1

    result = list(grouped.values())

    for item in result:

        item["deduplication_applied"] = (
            item["merged_recommendation_count"] > 1
        )

        if item["deduplication_applied"]:
            item["deduplication_reason"] = (
                "Multiple engines produced recommendations "
                "for the same normalized skill or action."
            )
        else:
            item["deduplication_reason"] = None

    for item in result:

        item["priority_scoring"] = (
            calculate_recommendation_priority(item)
        )

        item["priority_score"] = (
            item["priority_scoring"]["score"]
        )


    result.sort(
        key=lambda item: (
            PRIORITY_ORDER.get(item["priority"], 5),
            -item["priority_score"]
        )
    )

    return result


def generate_recommendation_intelligence(
    career_readiness,
    skill_gap_analysis,
    achievement_intelligence
):

    raw_recommendations = collect_recommendations(
        career_readiness,
        skill_gap_analysis,
        achievement_intelligence
    )

    unified_recommendations = deduplicate_recommendations(
        raw_recommendations
    )

    priority_distribution = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "optional": 0
    }

    for item in unified_recommendations:

        priority = item["priority"]

        priority_distribution[priority] += 1

    merged_count = sum(
        item["merged_recommendation_count"] - 1
        for item in unified_recommendations
    )

    return {
        "total_raw_recommendations": len(raw_recommendations),

        "total_unified_recommendations": len(
            unified_recommendations
        ),

        "priority_scoring_method": {
            "name": "CareerIQ Explainable Recommendation Priority",
            "version": "1.0",

            "weights": {
                "existing_priority": 0.50,
                "skill_importance": 0.30,
                "multi_engine_support": 0.20
            },

            "score_range": {
                "minimum": 0,
                "maximum": 100
            },

            "limitations": [
                "Scores are heuristic and are not scientifically validated.",
                "Source agreement does not establish factual correctness.",
                "Skill importance uses numeric priorities supplied by the skill gap engine.",
                "A neutral default is used when numeric skill priority is unavailable."
            ]
        },

        "duplicate_recommendations_merged": merged_count,

        "priority_distribution": priority_distribution,

        "recommendations": unified_recommendations,

        "methodology": (
            "Recommendations are collected from existing CareerIQ "
            "engines, normalized, and merged when they refer to "
            "the same skill or identical action. Priority reflects "
            "the strongest priority supplied by the source engines."
        ),

        "limitations": [
            "Recommendation deduplication uses normalized skill "
            "names or identical normalized action text.",
            "Semantically similar actions with different wording "
            "may not always be identified as duplicates.",
            "Priority values are inherited from existing heuristic "
            "engines and are not independently validated."
        ]
    }


# ==================================================
# INTELLIGENCE SUMMARY
# ==================================================

def generate_intelligence_summary(
    career_readiness,
    skill_gap_analysis,
    achievement_intelligence
):

    recommendation_intelligence = (
        generate_recommendation_intelligence(
            career_readiness,
            skill_gap_analysis,
            achievement_intelligence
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

        # Preserve the original summary field.
        "prioritized_actions": (
            recommendation_intelligence["recommendations"]
        ),

        # New v1.1 intelligence layer.
        "recommendation_intelligence": (
            recommendation_intelligence
        ),

        "interpretation": (
            "The readiness score summarizes extracted resume "
            "alignment using the existing CareerIQ assessment "
            "model. Recommendations combine existing engine "
            "outputs and are not independently verified. Review "
            "the component evidence and extraction diagnostics "
            "before acting."
        )
    }

# ==================================================
# CAREER EXPLANATIONS
# ==================================================

def _normalize_text_items(items):

    if not isinstance(items, list):
        return []

    result = []
    seen = set()

    for item in items:

        if isinstance(item, str):
            value = item.strip()

        elif isinstance(item, dict):
            value = (
                item.get("skill")
                or item.get("name")
                or item.get("title")
                or ""
            )

            if not isinstance(value, str):
                continue

            value = value.strip()

        else:
            continue

        if not value:
            continue

        key = value.casefold()

        if key not in seen:
            seen.add(key)
            result.append(value)

    return result


def _extract_skill_evidence(candidate_intelligence):

    skill_intelligence = candidate_intelligence.get(
        "skill_intelligence", []
    )

    evidence_by_skill = {}

    if not isinstance(skill_intelligence, list):
        return evidence_by_skill

    for item in skill_intelligence:

        if not isinstance(item, dict):
            continue

        skill = item.get("skill")

        if not isinstance(skill, str) or not skill.strip():
            continue

        evidence_by_skill[skill.casefold()] = {
            "skill": skill.strip(),
            "evidence_assessment": item.get(
                "evidence_assessment", "unclear"
            ),
            "evidence_count": item.get("evidence_count", 0),
            "positive_evidence_count": item.get(
                "positive_evidence_count", 0
            ),
            "negative_evidence_count": item.get(
                "negative_evidence_count", 0
            ),
            "has_mixed_evidence": item.get(
                "has_mixed_evidence", False
            )
        }

    return evidence_by_skill


def generate_career_explanations(
    career_readiness,
    skill_gap_analysis,
    candidate_intelligence
):

    """
    Explain how the candidate's extracted profile aligns
    with the selected target role.

    Separates:
    - Missing skills
    - Detected skills with weak evidence
    - Skills with supporting evidence
    - Candidate strengths
    """

    components = career_readiness.get(
        "components", {}
    )

    required_coverage = components.get(
        "required_skill_coverage", {}
    )

    supporting_evidence = components.get(
        "supporting_evidence", {}
    )

    project_relevance = components.get(
        "project_relevance", {}
    )

    experience_relevance = components.get(
        "experience_relevance", {}
    )

    # ----------------------------------------------
    # Missing role skills
    # ----------------------------------------------

    missing_skills = _normalize_text_items(
        required_coverage.get("missing_skills", [])
    )

    if not missing_skills:

        missing_skills = _normalize_text_items([
            item.get("skill")
            for item in skill_gap_analysis.get(
                "skill_gaps", []
            )
            if isinstance(item, dict)
        ])

    # ----------------------------------------------
    # Skills with weak or unverified evidence
    # ----------------------------------------------

    weak_evidence_skills = _normalize_text_items(
        supporting_evidence.get(
            "weak_or_unverified_skills", []
        )
    )

    # ----------------------------------------------
    # Skills with supporting evidence
    # ----------------------------------------------

    supported_skills = _normalize_text_items(
        supporting_evidence.get(
            "supported_skills", []
        )
    )

    # ----------------------------------------------
    # Candidate strengths
    # ----------------------------------------------

    candidate_strengths = (
        candidate_intelligence.get(
            "candidate_strengths"
        )
        or candidate_intelligence.get("strengths")
        or []
    )

    if isinstance(candidate_strengths, list):

        strength_items = []

        for item in candidate_strengths:

            if isinstance(item, dict):

                description = (
                    item.get("skill")
                    or item.get("title")
                    or item.get("description")
                )

                if description:
                    strength_items.append(description)

            elif isinstance(item, str):
                strength_items.append(item)

    else:
        strength_items = []

    candidate_strengths = _normalize_text_items(
        strength_items
    )

    # ----------------------------------------------
    # Evidence details
    # ----------------------------------------------

    evidence_by_skill = _extract_skill_evidence(
        candidate_intelligence
    )

    skill_evidence_summary = []

    all_relevant_skills = _normalize_text_items(
        missing_skills
        + weak_evidence_skills
        + supported_skills
    )

    for skill in all_relevant_skills:

        evidence = evidence_by_skill.get(
            skill.casefold()
        )

        if evidence:

            skill_evidence_summary.append({
                "skill": skill,
                "evidence_assessment": (
                    evidence["evidence_assessment"]
                ),
                "evidence_count": evidence["evidence_count"],
                "positive_evidence_count": (
                    evidence["positive_evidence_count"]
                ),
                "negative_evidence_count": (
                    evidence["negative_evidence_count"]
                ),
                "has_mixed_evidence": (
                    evidence["has_mixed_evidence"]
                )
            })

    # ----------------------------------------------
    # Generate explanations
    # ----------------------------------------------

    observations = []

    readiness_score = career_readiness.get(
        "readiness_score"
    )

    readiness_category = career_readiness.get(
        "readiness_category"
    )

    if readiness_score is not None:

        observations.append(
            f"The extracted profile received a career "
            f"readiness score of {readiness_score}."
        )

    if readiness_category:

        observations.append(
            f"The existing readiness engine classified "
            f"the profile as '{readiness_category}'."
        )

    if missing_skills:

        observations.append(
            f"{len(missing_skills)} required role skills "
            "were not detected in the supplied profile."
        )

    if weak_evidence_skills:

        observations.append(
            f"{len(weak_evidence_skills)} detected skills "
            "have weak or unverified supporting evidence."
        )

    if supported_skills:

        observations.append(
            f"{len(supported_skills)} skills have supporting "
            "evidence identified by the readiness engine."
        )

    if not missing_skills and not weak_evidence_skills:

        observations.append(
            "The readiness engine did not identify missing "
            "or weakly supported required skills."
        )

    return {

        "target_role": career_readiness.get("target_role"),

        "readiness_overview": {
            "score": readiness_score,
            "category": readiness_category,
            "explanation": (
                "The readiness assessment combines required "
                "skill coverage, supporting evidence, project "
                "relevance and experience relevance."
            )
        },

        "role_alignment": {
            "required_skill_coverage_explanation": (
                required_coverage.get("explanation")
            ),
            "supporting_evidence_explanation": (
                supporting_evidence.get("explanation")
            ),
            "project_relevance_explanation": (
                project_relevance.get("explanation")
            ),
            "experience_relevance_explanation": (
                experience_relevance.get("explanation")
            )
        },

        "candidate_strengths": candidate_strengths,

        "supported_skills": supported_skills,

        "missing_skills": missing_skills,

        "weak_evidence_skills": weak_evidence_skills,

        "skill_evidence_details": skill_evidence_summary,

        "key_observations": observations,

        "interpretation": (
            "Missing skills represent skills not detected in "
            "the supplied profile. Weak-evidence skills were "
            "detected but lack sufficiently strong supporting "
            "evidence. Neither classification proves that the "
            "candidate lacks the underlying ability."
        ),

        "limitations": [
            "Explanations are based on extracted profile information.",
            "Candidate-provided claims are not independently verified.",
            "Detected skills do not establish practical proficiency.",
            "Missing resume information does not prove missing ability."
        ]
    }


# ==================================================
# UNIFIED DEVELOPMENT STRATEGY
# ==================================================

def generate_unified_development_strategy(
    career_explanations,
    career_development_plan,
    recommendation_intelligence
):

    """
    Connect skill gaps, learning roadmap steps and unified
    recommendations into an actionable development strategy.
    """

    missing_skills = _normalize_text_items(
        career_explanations.get("missing_skills", [])
    )

    weak_evidence_skills = [
        skill
        for skill in _normalize_text_items(
            career_explanations.get("weak_evidence_skills", [])
        )
        if skill.casefold() not in {
            missing.casefold() for missing in missing_skills
        }
    ]

    supported_skills = _normalize_text_items(
        career_explanations.get("supported_skills", [])
    )

    # ----------------------------------------------
    # Index roadmap items by skill
    # ----------------------------------------------

    roadmap = career_development_plan.get(
        "learning_roadmap", []
    )

    if not isinstance(roadmap, list):
        roadmap = []

    roadmap_by_skill = {}

    for item in roadmap:

        if not isinstance(item, dict):
            continue

        skill = item.get("skill")

        if not isinstance(skill, str) or not skill.strip():
            continue

        roadmap_by_skill[skill.casefold()] = item

    # ----------------------------------------------
    # Build skill development actions
    # ----------------------------------------------

    skill_actions = []

    for skill in missing_skills:

        roadmap_item = roadmap_by_skill.get(
            skill.casefold(), {}
        )

        skill_actions.append({

            "skill": skill,

            "development_type": "skill_acquisition",

            "reason": (
                "This required role skill was not detected "
                "in the supplied candidate profile."
            ),

            "learning_step": roadmap_item.get("step"),

            "prerequisites": _normalize_text_items(
                roadmap_item.get("prerequisites", [])
            ),

            "difficulty": roadmap_item.get("difficulty"),

            "estimated_hours": roadmap_item.get(
                "estimated_hours"
            ),

            "learning_objectives": (
                roadmap_item.get("learning_objectives", [])
            ),

            "practical_project": roadmap_item.get(
                "practical_project"
            ),

            "completion_milestones": (
                roadmap_item.get("completion_milestones", [])
            )
        })

    for skill in weak_evidence_skills:

        roadmap_item = roadmap_by_skill.get(
            skill.casefold(), {}
        )

        skill_actions.append({

            "skill": skill,

            "development_type": "evidence_strengthening",

            "reason": (
                "This skill was detected, but the available "
                "profile evidence may not sufficiently demonstrate "
                "practical or professional application."
            ),

            "learning_step": roadmap_item.get("step"),

            "prerequisites": _normalize_text_items(
                roadmap_item.get("prerequisites", [])
            ),

            "difficulty": roadmap_item.get("difficulty"),

            "estimated_hours": roadmap_item.get(
                "estimated_hours"
            ),

            "learning_objectives": (
                roadmap_item.get("learning_objectives", [])
            ),

            "practical_project": roadmap_item.get(
                "practical_project"
            ),

            "completion_milestones": (
                roadmap_item.get("completion_milestones", [])
            )
        })

    # ----------------------------------------------
    # Unified recommended actions
    # ----------------------------------------------

    recommendations = recommendation_intelligence.get(
        "recommendations", []
    )

    if not isinstance(recommendations, list):
        recommendations = []

    recommended_actions = []

    for recommendation in recommendations:

        if not isinstance(recommendation, dict):
            continue

        related_skills = _normalize_text_items(
            recommendation.get("skills", [])
        )

        related_roadmap_steps = []

        for skill in related_skills:

            roadmap_item = roadmap_by_skill.get(
                skill.casefold()
            )

            if roadmap_item:

                related_roadmap_steps.append({
                    "skill": skill,
                    "step": roadmap_item.get("step"),
                    "practical_project": roadmap_item.get(
                        "practical_project"
                    ),
                    "estimated_hours": roadmap_item.get(
                        "estimated_hours"
                    )
                })

        recommended_actions.append({

            "action": recommendation.get("action"),

            "priority": recommendation.get("priority"),

            "priority_score": recommendation.get(
                "priority_score"
            ),

            "sources": recommendation.get("sources", []),

            "related_skills": related_skills,

            "related_roadmap_steps": related_roadmap_steps
        })

    # ----------------------------------------------
    # Development strategy summary
    # ----------------------------------------------

    total_estimated_hours = career_development_plan.get(
        "total_estimated_hours"
    )

    total_skills_to_learn = career_development_plan.get(
        "total_skills_to_learn",
        len(roadmap)
    )

    if total_estimated_hours is None:

        total_estimated_hours = sum(
            item["estimated_hours"]
            for item in roadmap
            if (
                isinstance(item, dict)
                and isinstance(
                    item.get("estimated_hours"),
                    (int, float)
                )
                and not isinstance(
                    item.get("estimated_hours"),
                    bool
                )
            )
        )

    return {

        "strategy_version": "1.0",

        "target_role": career_explanations.get(
            "target_role"
        ),

        "development_summary": {

            "missing_skill_count": len(missing_skills),

            "weak_evidence_skill_count": len(
                weak_evidence_skills
            ),

            "supported_skill_count": len(
                supported_skills
            ),

            "roadmap_skill_count": total_skills_to_learn,

            "estimated_learning_hours": total_estimated_hours
        },

        "skill_development_actions": skill_actions,

        "learning_sequence": roadmap,

        "recommended_actions": recommended_actions,

        "development_guidance": [

            "Address prerequisite skills before dependent technologies.",

            "Build practical projects to demonstrate application "
            "of newly acquired skills.",

            "Strengthen evidence for detected skills through "
            "specific project contributions and measurable outcomes.",

            "Review achievement recommendations to improve the "
            "clarity and credibility of resume statements."
        ],

        "limitations": [

            "Learning duration estimates are approximate.",

            "Completing a learning roadmap does not guarantee proficiency.",

            "Practical projects should reflect genuine candidate work.",

            "Development actions are based on available extracted information."
        ]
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
    """

    # 1. Validate inputs

    validate_inputs(
        resume_text,
        target_role,
        candidate_name,
        achievements,
        candidate_facts
    )

    # 2. Generate legacy candidate profile

    legacy_profile = generate_candidate_profile(
        resume_text,
        target_role=target_role
    )

    # 3. Generate structured candidate profile

    structured_profile = build_candidate_profile(
        resume_text,
        candidate_name=candidate_name,
        target_roles=[target_role]
    )

    # 4. Candidate Intelligence

    candidate_intelligence = generate_candidate_intelligence(
        structured_profile
    )

    # 5. Career Readiness

    career_readiness = assess_career_readiness(
        legacy_profile,
        target_role
    )

    # 6. Skill Gap Analysis

    skill_gap_analysis = analyze_skill_gaps(
        legacy_profile,
        target_role
    )

    # 7. Career Development Roadmap

    candidate_skills = (
        legacy_profile.get("skills", {})
        .get("technical", [])
    )

    missing_skills = [
        item["skill"]
        for item in skill_gap_analysis.get(
            "skill_gaps", []
        )
        if isinstance(item, dict)
        and isinstance(item.get("skill"), str)
    ]

    career_development_plan = generate_learning_roadmap(
        missing_skills,
        candidate_skills
    )

    # 8. Achievement Intelligence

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

    # 9. Candidate Overview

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

    # 10. Unified Intelligence Summary

    intelligence_summary = generate_intelligence_summary(
        career_readiness,
        skill_gap_analysis,
        achievement_intelligence
    )

    # 10A. Career Explanations

    career_explanations = generate_career_explanations(
        career_readiness,
        skill_gap_analysis,
        candidate_intelligence
    )


    # 10B. Unified Development Strategy

    recommendation_intelligence = (
        intelligence_summary
        .get("recommendation_intelligence", {})
    )

    unified_development_strategy = (
        generate_unified_development_strategy(
            career_explanations,
            career_development_plan,
            recommendation_intelligence
        )
    )

    # 11. Trust and Reliability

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
            "or guarantee of job readiness.",

            "Recommendation deduplication is based on normalized "
            "skills and action text and may not identify every "
            "semantically equivalent recommendation."
        ]
    }

    # 12. Final Unified Report

    return {

        "engine": ENGINE_NAME,

        "engine_version": ENGINE_VERSION,

        "candidate_overview": candidate_overview,

        "candidate_intelligence": candidate_intelligence,

        "career_readiness": career_readiness,

        "skill_gap_analysis": skill_gap_analysis,

        "achievement_intelligence": achievement_intelligence,

        "career_development_plan": career_development_plan,

        "career_explanations": career_explanations,

        "unified_development_strategy": unified_development_strategy,

        "intelligence_summary": intelligence_summary,

        "trust_and_reliability": trust_and_reliability
    }