from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import csv
import io

from app.database import get_db
from app.models.user import User
from app.models.resume import Resume
from app.models.analysis import Job
from app.schemas.analysis import BatchJobRequest, BatchJobResponse, BatchJobResult
from app.utils.dependencies import get_current_user
from app.services.job_matcher import JobMatcher

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

# Initialize services
job_matcher = JobMatcher()


@router.post("/batch-analyze", response_model=BatchJobResponse)
async def batch_analyze_jobs(
    request: BatchJobRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Analyze multiple job descriptions against a resume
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
    
    # Normalize input: support either structured jobs or plain descriptions
    jobs_input = request.jobs or []
    if not jobs_input and request.job_descriptions:
        jobs_input = [
            {"title": f"Job {idx+1}", "company": "", "description": desc}
            for idx, desc in enumerate(request.job_descriptions)
            if isinstance(desc, str) and len(desc.strip()) > 0
        ]

    if not jobs_input:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No valid jobs provided. Send 'jobs' with {title, company, description} or 'job_descriptions' array."
        )

    # Perform batch matching
    match_results = job_matcher.batch_match_jobs(
        resume.raw_text,
        resume_skills,
        jobs_input
    )
    
    # Save jobs to database
    for result in match_results:
        new_job = Job(
            user_id=current_user.id,
            resume_id=resume.id,
            title=result["job_title"],
            company=result["company"],
            description=result.get("description", ""),  # If available
            match_score=result["match_score"],
            matched_skills=result["matched_skills"],
            missing_skills=result["missing_skills"]
        )
        db.add(new_job)
    
    db.commit()
    
    # Format response
    batch_results = [
        BatchJobResult(
            job_title=r["job_title"],
            company=r["company"],
            match_score=r["match_score"],
            matched_skills=r["matched_skills"],
            missing_skills=r["missing_skills"],
            rank=r["rank"]
        )
        for r in match_results
    ]
    
    # Calculate average
    avg_score = sum(r.match_score for r in batch_results) / len(batch_results) if batch_results else 0
    
    return {
        "results": batch_results,
        "total_jobs": len(batch_results),
        "average_match_score": round(avg_score, 1)
    }


@router.get("/", response_model=List[BatchJobResult])
async def list_analyzed_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    resume_id: int = None,
    skip: int = 0,
    limit: int = 50
):
    """
    List all analyzed jobs for the current user
    """
    query = db.query(Job).filter(Job.user_id == current_user.id)
    
    if resume_id:
        query = query.filter(Job.resume_id == resume_id)
    
    jobs = query.order_by(Job.match_score.desc()).offset(skip).limit(limit).all()
    
    # Format response
    results = [
        BatchJobResult(
            id=job.id,
            job_title=job.title,
            company=job.company,
            match_score=job.match_score,
            matched_skills=job.matched_skills or [],
            missing_skills=job.missing_skills or [],
            rank=idx + 1
        )
        for idx, job in enumerate(jobs)
    ]
    
    return results


@router.get("/export/csv")
async def export_jobs_csv(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    resume_id: int = None
):
    """
    Export analyzed jobs to CSV
    """
    query = db.query(Job).filter(Job.user_id == current_user.id)
    
    if resume_id:
        query = query.filter(Job.resume_id == resume_id)
    
    jobs = query.order_by(Job.match_score.desc()).all()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        "Rank",
        "Job Title",
        "Company",
        "Match Score",
        "Matched Skills",
        "Missing Skills"
    ])
    
    # Write data
    for idx, job in enumerate(jobs, 1):
        writer.writerow([
            idx,
            job.title,
            job.company,
            f"{job.match_score}%",
            ", ".join(job.matched_skills or []),
            ", ".join(job.missing_skills or [])
        ])
    
    # Get CSV content
    csv_content = output.getvalue()
    output.close()
    
    from fastapi.responses import StreamingResponse
    
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=job_matches_{resume_id or 'all'}.csv"
        }
    )


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a job analysis
    """
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    db.delete(job)
    db.commit()
    
    return None
