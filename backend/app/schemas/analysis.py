from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, List, Any


class JobMatchRequest(BaseModel):
    resume_id: int
    job_description: str
    job_title: Optional[str] = None
    company_name: Optional[str] = None


class SkillMatch(BaseModel):
    matched_skills: List[str]
    missing_skills: List[str]
    skill_match_percentage: float


class JobMatchResponse(BaseModel):
    match_score: float
    semantic_score: float
    skill_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    gap_analysis: Dict[str, Any]
    recommendations: List[str]


class ImprovementRequest(BaseModel):
    resume_id: int
    section: str  # 'summary', 'experience', 'skills', etc.
    content: str
    tone: Optional[str] = "professional"  # professional, technical, executive


class ImprovementResponse(BaseModel):
    original: str
    improved: str
    suggestions: List[str]
    changes_made: List[str]


class ATSCheckResponse(BaseModel):
    ats_score: float
    issues: List[Dict[str, Any]]
    recommendations: List[str]
    severity_breakdown: Dict[str, int]


class AnalysisResponse(BaseModel):
    id: int
    resume_id: int
    job_title: Optional[str]
    company_name: Optional[str]
    match_score: float
    semantic_score: Optional[float]
    skill_score: Optional[float]
    matched_skills: Optional[List[str]]
    missing_skills: Optional[List[str]]
    created_at: datetime

    class Config:
        from_attributes = True


class BatchJobRequest(BaseModel):
    resume_id: int
    jobs: List[Dict[str, str]] | None = None  # List of {title, company, description}
    job_descriptions: List[str] | None = None  # Alternative: plain descriptions


class BatchJobResult(BaseModel):
    id: int | None = None
    job_title: str
    company: str
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    rank: int


class BatchJobResponse(BaseModel):
    results: List[BatchJobResult]
    total_jobs: int
    average_match_score: float
