from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base
import json

class Analysis(Base):
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    presentation_name = Column(String(255), nullable=False)
    ppt_file_path = Column(String(500), nullable=False)
    audio_file_path = Column(String(500), nullable=False)
    pdf_report_path = Column(String(500))
    
    # Overall Scores
    overall_score = Column(Float)
    audio_score = Column(Float)
    ppt_score = Column(Float)
    
    # Audio Analysis Scores
    pacing_score = Column(Float)
    pauses_score = Column(Float)
    emphasis_score = Column(Float)
    transitions_score = Column(Float)
    vocal_variety_score = Column(Float)
    content_coverage_score = Column(Float)
    
    # PPT Analysis Scores
    accuracy_score = Column(Float)
    completeness_score = Column(Float)
    relevance_score = Column(Float)
    conciseness_score = Column(Float)
    visual_appeal_score = Column(Float)
    
    # Detailed Analysis - stored as JSON text for SQLite
    slide_analysis_json = Column(Text, name="slide_analysis")
    transcription = Column(Text)
    detailed_feedback_json = Column(Text, name="detailed_feedback")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    is_archived = Column(Integer, default=0)
    
    user = relationship("User", back_populates="analyses")
    
    @property
    def slide_analysis(self):
        """Get slide_analysis as Python object"""
        if not self.slide_analysis_json:
            return []  # Return empty list instead of None
        try:
            result = json.loads(self.slide_analysis_json)
            return result if result is not None else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    @slide_analysis.setter
    def slide_analysis(self, value):
        """Set slide_analysis from Python object"""
        if value is None:
            self.slide_analysis_json = json.dumps([])
        else:
            self.slide_analysis_json = json.dumps(value)
    
    @property
    def detailed_feedback(self):
        """Get detailed_feedback as Python object"""
        if not self.detailed_feedback_json:
            return {}  # Return empty dict instead of None
        try:
            result = json.loads(self.detailed_feedback_json)
            return result if result is not None else {}
        except (json.JSONDecodeError, TypeError):
            return {}
    
    @detailed_feedback.setter
    def detailed_feedback(self, value):
        """Set detailed_feedback from Python object"""
        if value is None:
            self.detailed_feedback_json = json.dumps({})
        else:
            self.detailed_feedback_json = json.dumps(value)