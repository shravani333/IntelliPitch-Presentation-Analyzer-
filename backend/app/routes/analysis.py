from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
from datetime import datetime
from ..database import get_db
from ..models.user import User
from ..models.analysis import Analysis
from ..schemas.analysis import AnalysisResponse, AnalysisSummary
from ..services.analysis_service import AnalysisService
from ..services.pdf_service import PDFService
from ..utils.auth import get_current_active_user
from ..config import get_settings
from ..services.excel_service import ExcelService
from ..utils.validators import FileValidator
from ..utils.logger import app_logger
from slowapi import Limiter
from slowapi.util import get_remote_address


router = APIRouter(prefix="/api/analysis", tags=["Analysis"])
settings = get_settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)

@router.post("/upload", response_model=AnalysisResponse)
async def create_analysis(
    presentation_name: str = Form(...),
    ppt_file: UploadFile = File(...),
    audio_file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload presentation and audio file for analysis"""
    
    # Validate file types
    if not ppt_file.filename.endswith(('.ppt', '.pptx')):
        raise HTTPException(status_code=400, detail="Invalid presentation file format")
    
    if not audio_file.filename.endswith(('.mp3', '.wav', '.m4a')):
        raise HTTPException(status_code=400, detail="Invalid audio file format")
    
    # Create user directory
    user_dir = os.path.join(settings.UPLOAD_DIR, str(current_user.id))
    os.makedirs(user_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save files
    ppt_path = os.path.join(user_dir, f"{timestamp}_{ppt_file.filename}")
    audio_path = os.path.join(user_dir, f"{timestamp}_{audio_file.filename}")
    
    with open(ppt_path, "wb") as buffer:
        shutil.copyfileobj(ppt_file.file, buffer)
    
    with open(audio_path, "wb") as buffer:
        shutil.copyfileobj(audio_file.file, buffer)
    
    # Perform analysis
    analysis_service = AnalysisService()
    try:
        results = analysis_service.perform_full_analysis(ppt_path, audio_path)
    except Exception as e:
        # Cleanup files on error
        os.remove(ppt_path)
        os.remove(audio_path)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    
    # Create analysis record
    analysis = Analysis(
        user_id=current_user.id,
        presentation_name=presentation_name,
        ppt_file_path=ppt_path,
        audio_file_path=audio_path,
        overall_score=results['overall_score'],
        audio_score=results['audio_score'],
        ppt_score=results['ppt_score'],
        pacing_score=results['audio_scores']['pacing'],
        pauses_score=results['audio_scores']['pauses'],
        emphasis_score=results['audio_scores']['emphasis'],
        transitions_score=results['audio_scores']['transitions'],
        vocal_variety_score=results['audio_scores']['vocal_variety'],
        content_coverage_score=results['audio_scores']['content_coverage'],
        accuracy_score=results['ppt_scores']['accuracy'],
        completeness_score=results['ppt_scores']['completeness'],
        relevance_score=results['ppt_scores']['relevance'],
        conciseness_score=results['ppt_scores']['conciseness'],
        visual_appeal_score=results['ppt_scores']['visual_appeal'],
        slide_analysis=results['slide_analysis'],
        transcription=results['transcription'],
        detailed_feedback=results['detailed_feedback']
    )
    
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    
    # Generate PDF report
    pdf_service = PDFService()
    pdf_filename = f"report_{analysis.id}_{timestamp}.pdf"
    pdf_path = os.path.join(settings.REPORTS_DIR, pdf_filename)
    
    report_data = {
        'presentation_name': presentation_name,
        'overall_score': results['overall_score'],
        'audio_score': results['audio_score'],
        'ppt_score': results['ppt_score'],
        'audio_scores': results['audio_scores'],
        'ppt_scores': results['ppt_scores'],
        'slide_analysis': results['slide_analysis'],
        'detailed_feedback': results['detailed_feedback']
    }
    
    pdf_service.generate_analysis_report(report_data, pdf_path)
    
    analysis.pdf_report_path = pdf_path
    db.commit()
    db.refresh(analysis)
    
    return analysis

@router.get("/history", response_model=List[AnalysisSummary])
async def get_analysis_history(
    skip: int = 0,
    limit: int = 20,
    include_archived: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's analysis history"""
    query = db.query(Analysis).filter(Analysis.user_id == current_user.id)
    
    if not include_archived:
        query = query.filter(Analysis.is_archived == 0)
    
    analyses = query.order_by(Analysis.created_at.desc()).offset(skip).limit(limit).all()
    
    return analyses

@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get specific analysis details"""
    try:
        analysis = db.query(Analysis).filter(
            Analysis.id == analysis_id,
            Analysis.user_id == current_user.id
        ).first()
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        # Ensure non-None values
        if analysis.slide_analysis is None:
            analysis.slide_analysis = []
        
        if analysis.detailed_feedback is None:
            analysis.detailed_feedback = {
                'grade': 'N/A',
                'overall_assessment': 'Analysis pending',
                'strengths': [],
                'areas_for_improvement': [],
                'recommendations': []
            }
        
        return analysis
    
    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"Error retrieving analysis {analysis_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error retrieving analysis: {str(e)}")

@router.get("/{analysis_id}/report")
async def download_report(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Download PDF report"""
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if not analysis.pdf_report_path or not os.path.exists(analysis.pdf_report_path):
        raise HTTPException(status_code=404, detail="Report not found")
    
    return FileResponse(
        analysis.pdf_report_path,
        media_type="application/pdf",
        filename=f"presentation_analysis_{analysis_id}.pdf"
    )

@router.get("/{analysis_id}/transcript")
async def download_transcript(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Download transcript as PDF"""
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if not analysis.transcription:
        raise HTTPException(status_code=404, detail="Transcript not available")
    
    # Generate transcript PDF
    pdf_service = PDFService()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_filename = f"transcript_{analysis_id}_{timestamp}.pdf"
    pdf_path = os.path.join(settings.REPORTS_DIR, pdf_filename)
    
    # Parse segments from slide_analysis if available
    segments = []
    total_duration = 0
    
    if analysis.slide_analysis:
        for slide in analysis.slide_analysis:
            if 'audio_segment' in slide and 'timing' in slide:
                segments.append({
                    'start': slide['timing'].get('start', 0),
                    'end': slide['timing'].get('end', 0),
                    'text': slide['audio_segment']
                })
                total_duration = max(total_duration, slide['timing'].get('end', 0))
                print(f"total_duration in analysis.slide_analysis in routes analysis.py: {total_duration}")
                print(f"start: {slide['timing'].get('start', 0)}")
                print(f"end: {slide['timing'].get('end', 0)}")
                print(f"text: {'text': slide['audio_segment']}")
    
    transcript_data = {
        'presentation_name': analysis.presentation_name,
        'full_text': analysis.transcription,
        'segments': segments,
        'total_duration': total_duration
    }
    
    pdf_service.generate_transcript_pdf(transcript_data, pdf_path)
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"transcript_{analysis.presentation_name}.pdf"
    )

@router.get("/{analysis_id}/transcript-text")
async def get_transcript_text(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get transcript as plain text"""
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if not analysis.transcription:
        raise HTTPException(status_code=404, detail="Transcript not available")
    
    # Parse segments from slide_analysis
    segments = []
    if analysis.slide_analysis:
        for slide in analysis.slide_analysis:
            if 'audio_segment' in slide and 'timing' in slide:
                segments.append({
                    'start': slide['timing'].get('start', 0),
                    'end': slide['timing'].get('end', 0),
                    'text': slide['audio_segment']
                })
    
    return {
        "presentation_name": analysis.presentation_name,
        "transcript": analysis.transcription,
        "segments": segments,
        "created_at": analysis.created_at
    }

@router.patch("/{analysis_id}/archive")
async def archive_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Archive an analysis"""
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    analysis.is_archived = 1
    db.commit()
    
    return {"message": "Analysis archived successfully"}

@router.delete("/{analysis_id}")
async def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete an analysis"""
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    # Delete associated files
    if os.path.exists(analysis.ppt_file_path):
        os.remove(analysis.ppt_file_path)
    if os.path.exists(analysis.audio_file_path):
        os.remove(analysis.audio_file_path)
    if analysis.pdf_report_path and os.path.exists(analysis.pdf_report_path):
        os.remove(analysis.pdf_report_path)
    
    db.delete(analysis)
    db.commit()
    
    return {"message": "Analysis deleted successfully"}