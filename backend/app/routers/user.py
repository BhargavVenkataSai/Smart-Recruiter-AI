from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any, List
from datetime import datetime, timedelta

from app.database import get_db
from app.models.user import User
from app.models.resume import Resume
from app.models.analysis import Analysis, Job
from app.schemas.user import UserResponse
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/user", tags=["User"])


@router.get("/profile", response_model=UserResponse)
async def get_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user profile
    """
    return current_user


@router.get("/analytics/dashboard", response_model=Dict[str, Any])
async def get_analytics_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get analytics dashboard data for user
    """
    # Get user's resumes
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    resume_ids = [r.id for r in resumes]
    
    # Get analyses
    analyses = db.query(Analysis).filter(
        Analysis.resume_id.in_(resume_ids)
    ).all()
    
    # Get jobs
    jobs = db.query(Job).filter(Job.user_id == current_user.id).all()
    
    # Calculate statistics
    total_resumes = len(resumes)
    total_analyses = len(analyses)
    total_jobs = len(jobs)
    
    # Average quality score
    quality_scores = [r.quality_score for r in resumes if r.quality_score]
    avg_quality_score = sum(quality_scores) / len(quality_scores) if quality_scores else 0
    
    # Average match score
    match_scores = [a.match_score for a in analyses if a.match_score]
    avg_match_score = sum(match_scores) / len(match_scores) if match_scores else 0
    
    # Skills distribution (aggregate all skills from all resumes)
    all_skills = []
    for resume in resumes:
        parsed_data = resume.parsed_data or {}
        skills = parsed_data.get("skills", [])
        all_skills.extend(skills)
    
    # Count skill frequency
    from collections import Counter
    skill_counts = Counter(all_skills)
    top_skills = [
        {"skill": skill, "count": count}
        for skill, count in skill_counts.most_common(20)
    ]
    
    # Top missing skills across all analyses
    all_missing_skills = []
    for analysis in analyses:
        if analysis.missing_skills:
            all_missing_skills.extend(analysis.missing_skills)
    
    missing_skill_counts = Counter(all_missing_skills)
    top_missing_skills = [
        {"skill": skill, "count": count}
        for skill, count in missing_skill_counts.most_common(10)
    ]
    
    # Match score trend (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_analyses = [
        a for a in analyses 
        if a.created_at and a.created_at >= thirty_days_ago
    ]
    
    # Group by date
    match_score_trend = {}
    for analysis in recent_analyses:
        date_key = analysis.created_at.strftime('%Y-%m-%d')
        if date_key not in match_score_trend:
            match_score_trend[date_key] = []
        match_score_trend[date_key].append(analysis.match_score)
    
    trend_data = [
        {
            "date": date,
            "avg_score": sum(scores) / len(scores),
            "count": len(scores)
        }
        for date, scores in sorted(match_score_trend.items())
    ]
    
    # Recent activity
    recent_resumes = sorted(resumes, key=lambda r: r.created_at, reverse=True)[:5]
    recent_analyses_list = sorted(analyses, key=lambda a: a.created_at, reverse=True)[:5]
    
    return {
        "summary": {
            "total_resumes": total_resumes,
            "total_analyses": total_analyses,
            "total_jobs_analyzed": total_jobs,
            "avg_quality_score": round(avg_quality_score, 1),
            "avg_match_score": round(avg_match_score, 1)
        },
        "skills_distribution": top_skills,
        "top_missing_skills": top_missing_skills,
        "match_score_trend": trend_data,
        "recent_resumes": [
            {
                "id": r.id,
                "filename": r.filename,
                "quality_score": r.quality_score,
                "created_at": r.created_at
            }
            for r in recent_resumes
        ],
        "recent_analyses": [
            {
                "id": a.id,
                "job_title": a.job_title,
                "company_name": a.company_name,
                "match_score": a.match_score,
                "created_at": a.created_at
            }
            for a in recent_analyses_list
        ]
    }


@router.get("/analytics/skills-gap", response_model=Dict[str, Any])
async def get_skills_gap_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive skills gap analysis across all job applications
    """
    # Get user's resumes and analyses
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    resume_ids = [r.id for r in resumes]
    
    analyses = db.query(Analysis).filter(
        Analysis.resume_id.in_(resume_ids)
    ).all()
    
    # Aggregate current skills
    current_skills = set()
    for resume in resumes:
        parsed_data = resume.parsed_data or {}
        skills = parsed_data.get("skills", [])
        current_skills.update(skill.lower() for skill in skills)
    
    # Aggregate required skills and missing skills
    required_skills = set()
    missing_skills_list = []
    
    for analysis in analyses:
        if analysis.matched_skills:
            required_skills.update(skill.lower() for skill in analysis.matched_skills)
        if analysis.missing_skills:
            missing_skills_list.extend(analysis.missing_skills)
    
    # Count frequency of missing skills
    from collections import Counter
    missing_counts = Counter(skill.lower() for skill in missing_skills_list)
    
    # Prioritize skills to learn
    priority_skills = [
        {"skill": skill, "frequency": count, "priority": "High" if count >= 3 else "Medium"}
        for skill, count in missing_counts.most_common(15)
    ]
    
    # Calculate coverage
    total_required = len(required_skills) if required_skills else 1
    covered = len(current_skills.intersection(required_skills))
    coverage_percentage = (covered / total_required) * 100
    
    return {
        "coverage_percentage": round(coverage_percentage, 1),
        "current_skills_count": len(current_skills),
        "required_skills_count": len(required_skills),
        "gap_count": len(missing_counts),
        "priority_skills_to_learn": priority_skills,
        "skill_categories": {
            "strong": list(current_skills.intersection(required_skills))[:10],
            "gaps": [item["skill"] for item in priority_skills[:5]]
        }
    }
