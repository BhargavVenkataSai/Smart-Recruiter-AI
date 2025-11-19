from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, List, Any


class ResumeUpload(BaseModel):
    pass  # File will be handled separately


class ParsedData(BaseModel):
    skills: List[str] = []
    experience_years: Optional[float] = None
    education: List[str] = []
    contact_info: Dict[str, str] = {}
    sections: Dict[str, str] = {}
    summary: Optional[str] = None
    experience: Optional[str] = None
    projects: Optional[str] = None


class ResumeResponse(BaseModel):
    id: int
    user_id: int
    filename: str
    raw_text: str
    parsed_data: Optional[Dict[str, Any]]
    quality_score: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True


class ResumeQualityScore(BaseModel):
    overall_score: float
    completeness_score: float
    formatting_score: float
    content_score: float
    keyword_score: float
    details: Dict[str, Any]
