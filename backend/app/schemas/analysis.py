from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, List

class SlideAnalysis(BaseModel):
    slide_number: int
    slide_title: str
    content_summary: str
    audio_segment: str
    timing: Dict[str, float]
    coverage_score: float
    feedback: List[str]

class AnalysisCreate(BaseModel):
    presentation_name: str

class AnalysisResponse(BaseModel):
    id: int
    presentation_name: str
    overall_score: float
    audio_score: float
    ppt_score: float
    
    pacing_score: float
    pauses_score: float
    emphasis_score: float
    transitions_score: float
    vocal_variety_score: float
    content_coverage_score: float
    
    accuracy_score: float
    completeness_score: float
    relevance_score: float
    conciseness_score: float
    visual_appeal_score: float
    
    slide_analysis: Optional[List[Dict]]
    detailed_feedback: Optional[Dict]
    created_at: datetime
    is_archived: bool
    pdf_report_path: Optional[str]
    
    class Config:
        from_attributes = True

class AnalysisSummary(BaseModel):
    id: int
    presentation_name: str
    overall_score: float
    created_at: datetime
    is_archived: bool
    
    class Config:
        from_attributes = True