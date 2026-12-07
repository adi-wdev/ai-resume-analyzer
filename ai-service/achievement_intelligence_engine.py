"""
Achievement Intelligence Engine

Central orchestration layer for CareerIQ's achievement intelligence system.

Combines:
1. Achievement quality scoring
2. Achievement analytics
3. Resume-level achievement analysis
4. Achievement completeness assessment
5. Evidence relevance analysis
6. Evidence-aware achievement rewriting
7. Achievement improvement prioritization
8. Achievement intelligence insights
9. Historical achievement progress tracking

This engine does not independently verify candidate claims.
"""

from achievement_scorer import score_achievement
from achievement_analytics import analyze_achievement_scores
from achievement_analyzer import analyze_achievement_quality

from achievement_completeness_assessor import (
    assess_achievement_completeness
)

from achievement_evidence_analyzer import (
    analyze_achievement_evidence
)

from achievement_rewriter import rewrite_achievement

from achievement_improvement_prioritizer import (
    prioritize_achievement_improvements
)

from achievement_intelligence_insights import (
    generate_achievement_intelligence_insights
)

from achievement_progress_tracker import (
    track_achievement_progress
)


ACCURACY_NOTICE = (
    "Achievement assessments are based on candidate-provided information "
    "and textual analysis. Claims and evidence have not been independently "
    "verified. Human review is required."
)


def run_achievement_intelligence(
    achievements=None,
    resume_text=None,
    candidate_facts=None,
    progress_snapshots=None
):
    """
    Run the unified achievement intelligence pipeline.

    Args:
        achievements (list[str], optional):
            Individual achievement statements to score.

        resume_text (str, optional):
            Complete resume text for resume-level achievement analysis.

        candidate_facts (dict, optional):
            Candidate-provided achievement facts for completeness,
            evidence analysis, and rewriting.

        progress_snapshots (list[dict], optional):
            Historical achievement assessment snapshots for
            tracking achievement progress.

    Returns:
        dict: Unified achievement intelligence report.
    """

    if achievements is None:
        achievements = []

    if not isinstance(achievements, list):
        raise ValueError("achievements must be a list.")

    if any(
        not isinstance(statement, str) or not statement.strip()
        for statement in achievements
    ):
        raise ValueError(
            "Every achievement must be a non-empty string."
        )

    if resume_text is not None and not isinstance(resume_text, str):
        raise ValueError("resume_text must be a string.")

    if candidate_facts is not None and not isinstance(candidate_facts, dict):
        raise ValueError("candidate_facts must be a dictionary.")

    # --------------------------------------------------
    # 1. Individual Achievement Quality Scoring
    # --------------------------------------------------

    scored_achievements = [
        {
            "original_statement": statement,
            **score_achievement(statement)
        }
        for statement in achievements
    ]

    # --------------------------------------------------
    # 2. Achievement Analytics
    # --------------------------------------------------

    analytics = analyze_achievement_scores(
        scored_achievements
    )

    # --------------------------------------------------
    # 3. Resume-Level Achievement Analysis
    # --------------------------------------------------

    resume_analysis = None

    if resume_text and resume_text.strip():
        resume_analysis = analyze_achievement_quality(
            resume_text
        )

    # --------------------------------------------------
    # 4. Completeness Assessment
    # --------------------------------------------------

    completeness = None

    if candidate_facts is not None:
        completeness = assess_achievement_completeness(
            candidate_facts
        )

    # --------------------------------------------------
    # 5. Evidence Relevance Analysis
    # --------------------------------------------------

    evidence_analysis = None

    if candidate_facts is not None:
        evidence_analysis = analyze_achievement_evidence(
            candidate_facts
        )

    # --------------------------------------------------
    # 6. Evidence-Aware Achievement Rewriting
    # --------------------------------------------------

    rewriting = None

    if candidate_facts is not None:
        rewriting = rewrite_achievement(
            candidate_facts,
            evidence_analysis=evidence_analysis
        )

    # --------------------------------------------------
    # 7. Achievement Improvement Prioritization
    # --------------------------------------------------

    improvement_priorities = prioritize_achievement_improvements({
        "achievement_analytics": analytics,
        "completeness_assessment": completeness,
        "evidence_analysis": evidence_analysis
    })

    # --------------------------------------------------
    # 8. Achievement Intelligence Insights
    # --------------------------------------------------

    intelligence_insights = generate_achievement_intelligence_insights({
        "scored_achievements": scored_achievements,
        "achievement_analytics": analytics,
        "completeness_assessment": completeness,
        "evidence_analysis": evidence_analysis
    })

    # --------------------------------------------------
    # 9. Historical Achievement Progress Tracking
    # --------------------------------------------------

    achievement_progress = None

    if progress_snapshots is not None:
        achievement_progress = track_achievement_progress(
            progress_snapshots
        )

    # --------------------------------------------------
    # 10. Unified Intelligence Report
    # --------------------------------------------------

    return {
        "engine": "Achievement Intelligence Engine",
        "engine_version": "1.4",

        "achievement_count": len(achievements),

        "scored_achievements": scored_achievements,

        "achievement_analytics": analytics,

        "resume_analysis": resume_analysis,

        "completeness_assessment": completeness,

        "evidence_analysis": evidence_analysis,

        "achievement_rewriting": rewriting,

        "improvement_priorities": improvement_priorities,

        "intelligence_insights": intelligence_insights,

        "achievement_progress": achievement_progress,

        "trust_and_reliability": {
            "independently_verified": False,
            "human_review_required": True,
            "accuracy_notice": ACCURACY_NOTICE
        }
    }
