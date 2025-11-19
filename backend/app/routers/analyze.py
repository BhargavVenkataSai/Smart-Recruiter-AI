from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.resume import Resume
from app.models.analysis import Analysis
from app.schemas.analysis import (
    JobMatchRequest,
    JobMatchResponse,
    ImprovementRequest,
    ImprovementResponse,
    ATSCheckResponse,
    AnalysisResponse
)
from app.utils.dependencies import get_current_user
from app.services.job_matcher import JobMatcher
from app.services.ai_improver import AIImprover
from app.services.ats_checker import ATSChecker

router = APIRouter(prefix="/api/analyze", tags=["Analysis"])

# Initialize services
job_matcher = JobMatcher()
ai_improver = AIImprover()
ats_checker = ATSChecker()


@router.post("/match", response_model=JobMatchResponse)
async def match_job(
    request: JobMatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calculate match score between resume and job description
    """
    # Get resume
    resume = db.query(Resume).filter(
        Resume.id == request.resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Extract resume data
    parsed_data = resume.parsed_data or {}
    resume_skills = parsed_data.get("skills", [])
    
    # Perform matching
    match_result = job_matcher.match_resume_to_job(
        resume.raw_text,
        resume_skills,
        request.job_description
    )
    
    # Save analysis to database
    new_analysis = Analysis(
        resume_id=resume.id,
        job_description=request.job_description,
        job_title=request.job_title,
        company_name=request.company_name,
        match_score=match_result["match_score"],
        semantic_score=match_result["semantic_score"],
        skill_score=match_result["skill_score"],
        matched_skills=match_result["matched_skills"],
        missing_skills=match_result["missing_skills"]
    )
    
    db.add(new_analysis)
    db.commit()
    
    return match_result


@router.post("/improve", response_model=ImprovementResponse)
async def improve_section(
    request: ImprovementRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI-powered improvement suggestions for resume section
    """
    # Verify resume ownership
    resume = db.query(Resume).filter(
        Resume.id == request.resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    try:
        # Get improvement suggestions
        if request.section == "bullet_point":
            result = ai_improver.improve_bullet_point(
                request.content,
                request.tone
            )
            suggestions = result.get("changes", [])
        else:
            result = ai_improver.improve_section(
                request.section,
                request.content,
                request.tone
            )
            suggestions = result.get("changes", [])
        
        # Add metrics suggestions if content section
        if request.section in ["experience", "projects"]:
            metrics = ai_improver.suggest_metrics_to_add(request.content)
            suggestions.extend(metrics[:2])
        
        return {
            "original": result["original"],
            "improved": result["improved"],
            "suggestions": suggestions,
            "changes_made": result.get("changes", [])
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating improvements: {str(e)}"
        )


@router.post("/ats-check", response_model=ATSCheckResponse)
async def check_ats_compatibility(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Check ATS compatibility of resume
    """
    # Get resume
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Extract resume data
    parsed_data = resume.parsed_data or {}
    sections = parsed_data.get("sections", {})
    contact_info = parsed_data.get("contact_info", {})
    skills = parsed_data.get("skills", [])
    
    # Perform ATS check
    ats_result = ats_checker.check_ats_compatibility(
        resume.raw_text,
        sections,
        contact_info,
        skills,
        resume.filename
    )
    
    # Update resume with ATS score
    # You could save this to the analysis table or update resume
    
    return ats_result


@router.get("/history", response_model=List[AnalysisResponse])
async def get_analysis_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """
    Get analysis history for current user
    """
    # Get all resumes for user
    user_resume_ids = db.query(Resume.id).filter(
        Resume.user_id == current_user.id
    ).all()
    
    resume_ids = [r[0] for r in user_resume_ids]
    
    # Get analyses for these resumes
    analyses = db.query(Analysis).filter(
        Analysis.resume_id.in_(resume_ids)
    ).order_by(Analysis.created_at.desc()).offset(skip).limit(limit).all()
    
    return analyses


@router.get("/history/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis_detail(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed analysis by ID
    """
    analysis = db.query(Analysis).join(Resume).filter(
        Analysis.id == analysis_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found"
        )
    
    return analysis
