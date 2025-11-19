from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
import aiofiles
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.resume import Resume
from app.schemas.resume import ResumeResponse, ResumeQualityScore
from app.utils.dependencies import get_current_user
from app.services.resume_parser import ResumeParser
from app.services.skill_extractor import SkillExtractor
from app.services.quality_scorer import QualityScorer
from app.config import settings

router = APIRouter(prefix="/api/resume", tags=["Resume"])

# Initialize services
resume_parser = ResumeParser()
skill_extractor = SkillExtractor()
quality_scorer = QualityScorer()


@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload and parse a resume (PDF or DOCX)
    """
    # Validate file type
    if not file.filename.lower().endswith(('.pdf', '.docx')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are supported"
        )
    
    # Check file size
    file_content = await file.read()
    if len(file_content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB"
        )
    
    try:
        # Parse resume
        parsed_data = resume_parser.parse_resume(file_content, file.filename)
        
        # Extract skills
        skills = skill_extractor.extract_skills_from_text(parsed_data["raw_text"])
        education = skill_extractor.extract_education(parsed_data["raw_text"])
        
        # Update parsed data with extracted skills and education
        parsed_data["skills"] = skills
        parsed_data["education"] = education
        
        # Calculate quality score
        quality_result = quality_scorer.calculate_overall_score(
            parsed_data["raw_text"],
            parsed_data["sections"],
            skills
        )
        
        # Save to database
        new_resume = Resume(
            user_id=current_user.id,
            filename=file.filename,
            raw_text=parsed_data["raw_text"],
            parsed_data=parsed_data,
            quality_score=quality_result["overall_score"]
        )
        
        db.add(new_resume)
        db.commit()
        db.refresh(new_resume)
        
        # Optionally save file to disk
        if not os.path.exists(settings.UPLOAD_DIR):
            os.makedirs(settings.UPLOAD_DIR)
        
        file_path = os.path.join(
            settings.UPLOAD_DIR,
            f"{current_user.id}_{new_resume.id}_{file.filename}"
        )
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        return new_resume
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing resume: {str(e)}"
        )


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific resume by ID
    """
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    return resume


@router.get("/", response_model=List[ResumeResponse])
async def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 10
):
    """
    List all resumes for the current user
    """
    resumes = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).order_by(Resume.created_at.desc()).offset(skip).limit(limit).all()
    
    return resumes


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a resume
    """
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    db.delete(resume)
    db.commit()
    
    return None


@router.get("/{resume_id}/quality-score", response_model=ResumeQualityScore)
async def get_quality_score(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed quality score for a resume
    """
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Recalculate quality score with details
    parsed_data = resume.parsed_data or {}
    sections = parsed_data.get("sections", {})
    skills = parsed_data.get("skills", [])
    
    quality_result = quality_scorer.calculate_overall_score(
        resume.raw_text,
        sections,
        skills
    )
    
    return quality_result
