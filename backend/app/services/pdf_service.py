from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from typing import Dict
import os

class PDFService:
    
    def generate_analysis_report(self, analysis_data: Dict, output_path: str) -> str:
        """Generate comprehensive PDF report"""
        
        doc = SimpleDocTemplate(output_path, pagesize=letter,
                              topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1e3a8a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        # Title
        story.append(Paragraph("Presentation Analysis Report", title_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Metadata
        meta_data = [
            ["Presentation Name:", analysis_data.get('presentation_name', 'N/A')],
            ["Analysis Date:", datetime.now().strftime("%B %d, %Y at %I:%M %p")],
            ["Overall Grade:", analysis_data['detailed_feedback']['grade']],
        ]
        
        meta_table = Table(meta_data, colWidths=[2*inch, 4*inch])
        meta_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#374151')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(meta_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Overall Score Section
        story.append(Paragraph("Overall Performance", heading_style))
        
        score_data = [
            ["Metric", "Score", "Grade"],
            ["Overall Score", f"{analysis_data['overall_score']:.1f}/100", 
             analysis_data['detailed_feedback']['grade']],
            ["Audio Delivery", f"{analysis_data['audio_score']:.1f}/100", 
             self._get_grade(analysis_data['audio_score'])],
            ["Presentation Content", f"{analysis_data['ppt_score']:.1f}/100", 
             self._get_grade(analysis_data['ppt_score'])],
        ]
        
        score_table = Table(score_data, colWidths=[2.5*inch, 1.5*inch, 1*inch])
        score_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 11),
            ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')]),
        ]))
        
        story.append(score_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Assessment
        story.append(Paragraph("Assessment", heading_style))
        assessment_text = analysis_data['detailed_feedback']['overall_assessment']
        story.append(Paragraph(assessment_text, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Audio Analysis Details
        story.append(Paragraph("Audio Delivery Analysis", heading_style))
        
        audio_data = [
            ["Parameter", "Score", "Status"],
            ["Pacing & Rhythm", f"{analysis_data['audio_scores']['pacing']:.1f}", 
             self._get_status(analysis_data['audio_scores']['pacing'])],
            ["Strategic Pauses", f"{analysis_data['audio_scores']['pauses']:.1f}", 
             self._get_status(analysis_data['audio_scores']['pauses'])],
            ["Keyword Emphasis", f"{analysis_data['audio_scores']['emphasis']:.1f}", 
             self._get_status(analysis_data['audio_scores']['emphasis'])],
            ["Smooth Transitions", f"{analysis_data['audio_scores']['transitions']:.1f}", 
             self._get_status(analysis_data['audio_scores']['transitions'])],
            ["Vocal Variety", f"{analysis_data['audio_scores']['vocal_variety']:.1f}", 
             self._get_status(analysis_data['audio_scores']['vocal_variety'])],
            ["Content Coverage", f"{analysis_data['audio_scores']['content_coverage']:.1f}", 
             self._get_status(analysis_data['audio_scores']['content_coverage'])],
        ]
        
        audio_table = Table(audio_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        audio_table.setStyle(self._get_detail_table_style())
        story.append(audio_table)
        story.append(Spacer(1, 0.3*inch))
        
        # PPT Analysis Details
        story.append(Paragraph("Presentation Content Analysis", heading_style))
        
        ppt_data = [
            ["Parameter", "Score", "Status"],
            ["Accuracy", f"{analysis_data['ppt_scores']['accuracy']:.1f}", 
             self._get_status(analysis_data['ppt_scores']['accuracy'])],
            ["Completeness", f"{analysis_data['ppt_scores']['completeness']:.1f}", 
             self._get_status(analysis_data['ppt_scores']['completeness'])],
            ["Relevance", f"{analysis_data['ppt_scores']['relevance']:.1f}", 
             self._get_status(analysis_data['ppt_scores']['relevance'])],
            ["Conciseness", f"{analysis_data['ppt_scores']['conciseness']:.1f}", 
             self._get_status(analysis_data['ppt_scores']['conciseness'])],
            ["Visual Appeal", f"{analysis_data['ppt_scores']['visual_appeal']:.1f}", 
             self._get_status(analysis_data['ppt_scores']['visual_appeal'])],
        ]
        
        ppt_table = Table(ppt_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        ppt_table.setStyle(self._get_detail_table_style())
        story.append(ppt_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Strengths
        if analysis_data['detailed_feedback']['strengths']:
            story.append(Paragraph("Strengths", heading_style))
            for strength in analysis_data['detailed_feedback']['strengths']:
                story.append(Paragraph(f"• {strength}", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Areas for Improvement
        if analysis_data['detailed_feedback']['areas_for_improvement']:
            story.append(Paragraph("Areas for Improvement", heading_style))
            for improvement in analysis_data['detailed_feedback']['areas_for_improvement']:
                story.append(Paragraph(f"• {improvement}", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Recommendations
        if analysis_data['detailed_feedback']['recommendations']:
            story.append(Paragraph("Recommendations", heading_style))
            for idx, recommendation in enumerate(analysis_data['detailed_feedback']['recommendations'], 1):
                story.append(Paragraph(f"{idx}. {recommendation}", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Page Break for Slide Analysis
        story.append(PageBreak())
        
        # Slide-by-Slide Analysis
        story.append(Paragraph("Slide-by-Slide Analysis", heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        for slide in analysis_data.get('slide_analysis', []):
            slide_heading = f"Slide {slide['slide_number']}: {slide['slide_title']}"
            story.append(Paragraph(slide_heading, styles['Heading3']))
            
            slide_details = [
                ["Duration:", f"{slide['timing']['duration']:.1f} seconds"],
                ["Coverage Score:", f"{slide['coverage_score']:.1f}%"],
            ]
            
            slide_table = Table(slide_details, colWidths=[1.5*inch, 4*inch])
            slide_table.setStyle(TableStyle([
                ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 9),
                ('FONT', (1, 0), (1, -1), 'Helvetica', 9),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            
            story.append(slide_table)
            
            if slide['feedback']:
                story.append(Paragraph("<b>Feedback:</b>", styles['Normal']))
                for feedback in slide['feedback']:
                    story.append(Paragraph(f"  • {feedback}", styles['Normal']))
            
            story.append(Spacer(1, 0.15*inch))
        
        # Build PDF
        doc.build(story)
        
        return output_path
    
    def generate_transcript_pdf(self, transcript_data: Dict, output_path: str) -> str:
        """Generate transcript-only PDF report"""
        
        doc = SimpleDocTemplate(output_path, pagesize=letter,
                              topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1e3a8a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        timestamp_style = ParagraphStyle(
            'TimestampStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#6b7280'),
            fontName='Helvetica-Oblique'
        )
        
        # Title
        story.append(Paragraph("Presentation Transcript", title_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Metadata
        meta_data = [
            ["Presentation Name:", transcript_data.get('presentation_name', 'N/A')],
            ["Generated On:", datetime.now().strftime("%B %d, %Y at %I:%M %p")],
            ["Total Duration:", self._format_duration(transcript_data.get('total_duration', 0))],
            ["Word Count:", str(len(transcript_data.get('full_text', '').split()))],
        ]
        
        meta_table = Table(meta_data, colWidths=[2*inch, 4*inch])
        meta_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#374151')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(meta_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Full Transcript
        story.append(Paragraph("Complete Transcript", heading_style))
        story.append(Spacer(1, 0.1*inch))
        
        full_text = transcript_data.get('full_text', '')
        
        # Split into paragraphs for better formatting
        paragraphs = full_text.split('\n')
        for para in paragraphs:
            if para.strip():
                # Escape special characters for ReportLab
                para_escaped = para.strip().replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(para_escaped, styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Timestamped Segments
        if transcript_data.get('segments'):
            story.append(PageBreak())
            story.append(Paragraph("Timestamped Transcript", heading_style))
            story.append(Spacer(1, 0.2*inch))
            
            for segment in transcript_data['segments']:
                # Timestamp header
                start_time = self._format_time(segment.get('start', 0))
                end_time = self._format_time(segment.get('end', 0))
                timestamp_text = f"[{start_time} - {end_time}]"
                
                story.append(Paragraph(timestamp_text, timestamp_style))
                story.append(Spacer(1, 0.05*inch))
                
                # Segment text
                segment_text = segment.get('text', '').strip()
                # Escape special characters
                segment_text = segment_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(segment_text, styles['Normal']))
                story.append(Spacer(1, 0.15*inch))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#9ca3af'),
            alignment=TA_CENTER
        )
        story.append(Paragraph(
            "Generated by Presentation Analyzer - AI-Powered Presentation Analysis",
            footer_style
        ))
        
        # Build PDF
        doc.build(story)
        
        return output_path
    
    def _format_duration(self, seconds: float) -> str:
        """Format duration in seconds to readable format"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        if minutes > 60:
            hours = minutes // 60
            minutes = minutes % 60
            return f"{hours}h {minutes}m {secs}s"
        return f"{minutes}m {secs}s"
    
    def _format_time(self, seconds: float) -> str:
        """Format time in seconds to MM:SS format"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"
    
    def _get_grade(self, score: float) -> str:
        """Convert score to grade"""
        if score >= 90: return "A+"
        elif score >= 85: return "A"
        elif score >= 80: return "A-"
        elif score >= 75: return "B+"
        elif score >= 70: return "B"
        elif score >= 65: return "B-"
        elif score >= 60: return "C+"
        else: return "C"
    
    def _get_status(self, score: float) -> str:
        """Get status based on score"""
        if score >= 80:
            return "Excellent"
        elif score >= 70:
            return "Good"
        elif score >= 60:
            return "Fair"
        else:
            return "Needs Work"
    
    def _get_detail_table_style(self):
        """Get standard table style for detail tables"""
        return TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
            ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')]),
        ])