
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

from skill_extractor import extract_skills, categorize_skills
from job_matcher import calculate_match
from evidence_extractor import extract_skill_evidence
from text_similarity import calculate_text_similarity
from hybrid_matcher import calculate_hybrid_match
from learning_recommender import generate_learning_roadmap
from resume_improver import generate_resume_improvements
from ats_checker import check_ats_compatibility
from pdf_parser import extract_text_from_pdf
from multi_job_matcher import compare_multiple_jobs
from candidate_profile import generate_candidate_profile
from skill_gap_analyzer import analyze_skill_gaps
from achievement_workflow import run_achievement_improvement_workflow
from achievement_intelligence_engine import run_achievement_intelligence
from achievement_session_service import (
    start_achievement_session,
    continue_achievement_session,
    retrieve_achievement_session
)
from candidate_profile_builder import build_candidate_profile
from candidate_intelligence_engine import generate_candidate_intelligence
from career_readiness_engine import assess_career_readiness
from unified_career_intelligence_engine import (
    generate_unified_career_intelligence
)
from achievement_progress_repository import (
    create_progress_snapshot,
    get_candidate_progress_snapshots
)

from achievement_progress_tracker import track_achievement_progress

app = FastAPI(
    title="AI Resume Analyzer",
    description="Python AI service for resume analysis",
    version="1.0.0"
)


# Request Model
class ResumeAnalysisRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    job_description: str = Field(min_length=1)

class ResumeEvidenceRequest(BaseModel):
    resume_text: str = Field(min_length=1)

class JobDescription(BaseModel):
    job_title: str = Field(min_length=1)
    job_description: str = Field(min_length=1)


class MultipleJobComparisonRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    jobs: list[JobDescription] = Field(min_length=1)

class LearningRoadmapRequest(BaseModel):
    missing_skills: list[str]
    candidate_skills: list[str] = Field(default_factory=list)

class ResumeImprovementRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    job_description: str = Field(min_length=1)

class ATSCheckRequest(BaseModel):
    resume_text: str = Field(min_length=1)

class CareerSkillGapRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    target_role: str = Field(min_length=1)

class CareerReadinessRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    target_role: str = Field(min_length=1)

class AchievementWorkflowRequest(BaseModel):
    original_statement: str = Field(min_length=1)
    candidate_answers: dict[str, str] = Field(default_factory=dict)

class AchievementIntelligenceRequest(BaseModel):
    achievements: list[str] = Field(default_factory=list)
    resume_text: str | None = None
    candidate_facts: dict | None = None
    progress_snapshots: list[dict] | None = None
    candidate_id: int | None = Field(default=None, gt=0)

class AchievementSessionRequest(BaseModel):
    original_statement: str = Field(min_length=1)


class AchievementSessionUpdateRequest(BaseModel):
    candidate_answers: dict[str, str] = Field(default_factory=dict)

class ResumeEvidenceRequest(BaseModel):
    resume_text: str = Field(min_length=1)

class CandidateIntelligenceRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    candidate_name: str | None = None
    target_roles: list[str] = Field(default_factory=list)

class UnifiedCareerIntelligenceRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    target_role: str = Field(min_length=1)
    candidate_name: str | None = None
    achievements: list[str] | None = None
    candidate_facts: dict | None = None


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Resume Analyzer AI Service",
        "status": "Running"
    }


@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):

    # Assignment 1: Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    pdf_bytes = await file.read()

    # Assignment 3: Validate file size
    if len(pdf_bytes) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="PDF file size cannot exceed 5 MB."
        )

    try:
        # Extract text from PDF
        result = extract_text_from_pdf(pdf_bytes)

        extracted_text = result["extracted_text"]

        # Assignment 4: Extract skills automatically
        extracted_skills = extract_skills(extracted_text)

        return {
            "message": result["message"],
            "filename": file.filename,
            "total_pages": result["total_pages"],
            "character_count": result["character_count"],
            "extracted_text": extracted_text,
            "extracted_skills": extracted_skills,
            "total_skills": len(extracted_skills)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        await file.close()


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Resume Analyzer"
    }


@app.post("/analyze")
def analyze_resume(request: ResumeAnalysisRequest):

    resume_words = request.resume_text.split()
    job_words = request.job_description.split()

    skills = extract_skills(request.resume_text)

    return {
        "message": "Resume analyzed successfully",
        "resume_word_count": len(resume_words),
        "job_description_word_count": len(job_words),
        "resume_character_count": len(request.resume_text),
        "job_description_character_count": len(request.job_description),
        "extracted_skills": skills,
        "skill_categories": categorize_skills(skills)
    }


@app.post("/extract-skills")
def extract_resume_skills(request: ResumeEvidenceRequest):

    skills = extract_skills(request.resume_text)

    return {
        "message": "Skills extracted successfully",
        "skills": skills,
        "total_skills": len(skills),
        "skill_categories": categorize_skills(skills)
    }

@app.post("/extract-evidence")
def extract_evidence(request: ResumeEvidenceRequest):

    evidence = extract_skill_evidence(request.resume_text)

    return {
        "message": "Resume evidence extracted successfully",
        "evidence": evidence,
        "total_skills": len(evidence)
    }

@app.post("/analyze-match")
def analyze_match(request: ResumeAnalysisRequest):

    result = calculate_match(
        request.resume_text,
        request.job_description
    )

    return {
        "message": "Resume analysis completed successfully",
        "analysis": result
    }

@app.post("/hybrid-match")
def hybrid_match(request: ResumeAnalysisRequest):

    result = calculate_hybrid_match(
        request.resume_text,
        request.job_description
    )

    return {
        "message": "Hybrid resume matching completed successfully",
        "analysis": result
    }

@app.post("/text-similarity")
def text_similarity(request: ResumeAnalysisRequest):

    result = calculate_text_similarity(
        request.resume_text,
        request.job_description
    )

    return {
        "message": "Text similarity calculated successfully",
        "analysis": result
    }

@app.post("/compare-jobs")
def compare_jobs(request: MultipleJobComparisonRequest):

    jobs = [
        job.model_dump()
        for job in request.jobs
    ]

    result = compare_multiple_jobs(
        request.resume_text,
        jobs
    )

    return {
        "message": "Multiple job comparison completed successfully",
        "analysis": result
    }

@app.post("/learning-roadmap")
def learning_roadmap(request: LearningRoadmapRequest):

    result = generate_learning_roadmap(
        request.missing_skills,
        request.candidate_skills
    )

    return {
        "message": "Learning roadmap generated successfully",
        "analysis": result
    }

@app.post("/improve-resume")
def improve_resume(request: ResumeImprovementRequest):

    result = generate_resume_improvements(
        request.resume_text,
        request.job_description
    )

    return {
        "message": "Resume improvement analysis completed successfully",
        "analysis": result
    }

@app.post("/check-ats")
def check_ats(request: ATSCheckRequest):

    result = check_ats_compatibility(
        request.resume_text
    )

    return {
        "message": "ATS compatibility check completed successfully",
        "analysis": result
    }


@app.post("/candidate-profile")
def create_candidate_profile(request: ResumeEvidenceRequest):

    try:
        profile = generate_candidate_profile(
            request.resume_text
        )

        return {
            "message": "Candidate intelligence profile generated successfully",
            "profile": profile
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/candidate-intelligence")
def create_candidate_intelligence(
    request: CandidateIntelligenceRequest
):

    try:
        # Step 1: Build structured candidate profile
        profile = build_candidate_profile(
            resume_text=request.resume_text,
            candidate_name=request.candidate_name,
            target_roles=request.target_roles
        )

        # Step 2: Generate evidence-aware intelligence
        intelligence = generate_candidate_intelligence(profile)

        return {
            "message": "Candidate intelligence generated successfully",
            "profile": profile.model_dump(mode="json"),
            "intelligence": intelligence
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/career-readiness")
def career_readiness(request: CareerReadinessRequest):
    """Generate an explainable, target-role readiness assessment."""
    try:
        profile = generate_candidate_profile(request.resume_text)
        result = assess_career_readiness(profile, request.target_role)
        return {
            "message": "Career readiness assessment completed successfully",
            "result": result
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

# ==========================================
# Unified Career Intelligence API
# ==========================================

@app.post("/unified-career-intelligence")
def unified_career_intelligence(
    request: UnifiedCareerIntelligenceRequest
):
    """
    Generate a complete CareerIQ career intelligence report.
    """

    try:
        result = generate_unified_career_intelligence(
            resume_text=request.resume_text,
            target_role=request.target_role,
            candidate_name=request.candidate_name,
            achievements=request.achievements,
            candidate_facts=request.candidate_facts
        )

        return {
            "message": "Unified career intelligence report generated successfully",
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/career-skill-gaps")
def career_skill_gaps(request: CareerSkillGapRequest):

    try:
        profile = generate_candidate_profile(
            request.resume_text
        )

        result = analyze_skill_gaps(
            profile,
            request.target_role
        )

        return {
            "message": "Career skill gap analysis completed successfully",
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/improve-achievement")
def improve_achievement(request: AchievementWorkflowRequest):

    try:
        result = run_achievement_improvement_workflow(
            request.original_statement,
            request.candidate_answers
        )

        return {
            "message": "Achievement improvement workflow completed successfully",
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/achievement-intelligence")
def achievement_intelligence(request: AchievementIntelligenceRequest):

    try:
        # Run the existing achievement intelligence engine.
        result = run_achievement_intelligence(
            achievements=request.achievements,
            resume_text=request.resume_text,
            candidate_facts=request.candidate_facts,
            progress_snapshots=(
                request.progress_snapshots
                if request.candidate_id is None
                else None
            )
        )

        # Automatic historical tracking for registered candidates.
        if request.candidate_id is not None:

            analytics = result.get("achievement_analytics") or {}

            average_score = analytics.get("average_score")

            # Save only assessments with a valid average score.
            if average_score is not None:

                dimension_analysis = analytics.get(
                    "dimension_analysis",
                    {}
                )

                dimension_averages = {
                    dimension: details.get("average_score")
                    for dimension, details in dimension_analysis.items()
                    if isinstance(details, dict)
                    and details.get("average_score") is not None
                }

                create_progress_snapshot(
                    candidate_id=request.candidate_id,
                    average_achievement_score=average_score,
                    dimension_averages=dimension_averages,
                    achievement_count=analytics.get(
                        "total_achievements", 0
                    ),
                    engine_version=result.get("engine_version", "unknown")
                )

            # Retrieve all historical snapshots.
            historical_snapshots = get_candidate_progress_snapshots(
                request.candidate_id
            )

            progress_data = [
                {
                    "average_achievement_score": snapshot.average_achievement_score,
                    "dimension_averages": snapshot.dimension_averages
                }
                for snapshot in historical_snapshots
            ]

            # Calculate progress using the existing tracker.
            result["achievement_progress"] = (
                track_achievement_progress(progress_data)
                if progress_data
                else None
            )

        return {
            "message": "Achievement intelligence analysis completed successfully",
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
# ==========================================
# Achievement Session APIs
# ==========================================

@app.post("/achievement-sessions")
def create_achievement_session_api(
    request: AchievementSessionRequest
):

    try:
        session = start_achievement_session(
            request.original_statement
        )

        return {
            "message": "Achievement session created successfully",
            "session": session
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@app.patch("/achievement-sessions/{session_id}")
def update_achievement_session_api(
    session_id: str,
    request: AchievementSessionUpdateRequest
):

    try:
        session = continue_achievement_session(
            session_id,
            request.candidate_answers
        )

        if session is None:
            raise HTTPException(
                status_code=404,
                detail="Achievement session not found."
            )

        return {
            "message": "Achievement session updated successfully",
            "session": session
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@app.get("/achievement-sessions/{session_id}")
def get_achievement_session_api(session_id: str):

    try:
        session = retrieve_achievement_session(session_id)

        if session is None:
            raise HTTPException(
                status_code=404,
                detail="Achievement session not found."
            )

        return {
            "message": "Achievement session retrieved successfully",
            "session": session
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@app.get("/about")
def about():
    return {
        "project": "AI Resume Analyzer",
        "developer": "Kumar Aditya",
        "technology": "Python and FastAPI",
        "version": "1.0"
    }



