"""
Excel/CSV export service
"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.chart import BarChart, Reference
from typing import Dict
import csv
from datetime import datetime

class ExcelService:
    """Generate Excel reports with charts and formatting"""
    
    def generate_analysis_excel(self, analysis_data: Dict, output_path: str) -> str:
        """Generate comprehensive Excel report"""
        
        wb = openpyxl.Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Create sheets
        self._create_summary_sheet(wb, analysis_data)
        self._create_audio_analysis_sheet(wb, analysis_data)
        self._create_ppt_analysis_sheet(wb, analysis_data)
        self._create_slide_details_sheet(wb, analysis_data)
        
        # Save workbook
        wb.save(output_path)
        
        return output_path
    
    def _create_summary_sheet(self, wb, data: Dict):
        """Create summary sheet"""
        ws = wb.create_sheet("Summary", 0)
        
        # Title
        ws['A1'] = "Presentation Analysis Summary"
        ws['A1'].font = Font(size=16, bold=True, color="1F4E78")
        ws.merge_cells('A1:D1')
        
        # Metadata
        ws['A3'] = "Presentation Name:"
        ws['B3'] = data.get('presentation_name', 'N/A')
        ws['A4'] = "Analysis Date:"
        ws['B4'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ws['A5'] = "Overall Grade:"
        ws['B5'] = data['detailed_feedback']['grade']
        
        # Make labels bold
        for row in range(3, 6):
            ws[f'A{row}'].font = Font(bold=True)
        
        # Scores section
        ws['A7'] = "Scores"
        ws['A7'].font = Font(size=14, bold=True)
        
        scores_data = [
            ['Metric', 'Score', 'Grade'],
            ['Overall Score', data['overall_score'], data['detailed_feedback']['grade']],
            ['Audio Delivery', data['audio_score'], self._get_grade(data['audio_score'])],
            ['Presentation Content', data['ppt_score'], self._get_grade(data['ppt_score'])],
        ]
        
        start_row = 8
        for i, row_data in enumerate(scores_data):
            for j, value in enumerate(row_data):
                cell = ws.cell(row=start_row + i, column=j + 1, value=value)
                if i == 0:  # Header row
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                    cell.alignment = Alignment(horizontal='center')
        
        # Set column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
    
    def _create_audio_analysis_sheet(self, wb, data: Dict):
        """Create audio analysis sheet with chart"""
        ws = wb.create_sheet("Audio Analysis")
        
        # Title
        ws['A1'] = "Audio Delivery Analysis"
        ws['A1'].font = Font(size=14, bold=True)
        
        # Headers
        headers = ['Parameter', 'Score', 'Status']
        for i, header in enumerate(headers):
            cell = ws.cell(row=3, column=i + 1, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        
        # Data
        audio_metrics = [
            ['Pacing & Rhythm', data['audio_scores']['pacing']],
            ['Strategic Pauses', data['audio_scores']['pauses']],
            ['Keyword Emphasis', data['audio_scores']['emphasis']],
            ['Smooth Transitions', data['audio_scores']['transitions']],
            ['Vocal Variety', data['audio_scores']['vocal_variety']],
            ['Content Coverage', data['audio_scores']['content_coverage']],
        ]
        
        for i, (metric, score) in enumerate(audio_metrics):
            row = i + 4
            ws.cell(row=row, column=1, value=metric)
            ws.cell(row=row, column=2, value=round(score, 2))
            ws.cell(row=row, column=3, value=self._get_status(score))
        
        # Create chart
        chart = BarChart()
        chart.title = "Audio Delivery Scores"
        chart.y_axis.title = "Score"
        
        data_ref = Reference(ws, min_col=2, min_row=3, max_row=9)
        cats = Reference(ws, min_col=1, min_row=4, max_row=9)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats)
        
        ws.add_chart(chart, "E3")
        
        # Column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
    
    def _create_ppt_analysis_sheet(self, wb, data: Dict):
        """Create PPT analysis sheet with chart"""
        ws = wb.create_sheet("PPT Analysis")
        
        # Title
        ws['A1'] = "Presentation Content Analysis"
        ws['A1'].font = Font(size=14, bold=True)
        
        # Headers
        headers = ['Parameter', 'Score', 'Status']
        for i, header in enumerate(headers):
            cell = ws.cell(row=3, column=i + 1, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
        
        # Data
        ppt_metrics = [
            ['Accuracy', data['ppt_scores']['accuracy']],
            ['Completeness', data['ppt_scores']['completeness']],
            ['Relevance', data['ppt_scores']['relevance']],
            ['Conciseness', data['ppt_scores']['conciseness']],
            ['Visual Appeal', data['ppt_scores']['visual_appeal']],
        ]
        
        for i, (metric, score) in enumerate(ppt_metrics):
            row = i + 4
            ws.cell(row=row, column=1, value=metric)
            ws.cell(row=row, column=2, value=round(score, 2))
            ws.cell(row=row, column=3, value=self._get_status(score))
        
        # Create chart
        chart = BarChart()
        chart.title = "PPT Content Scores"
        chart.y_axis.title = "Score"
        
        data_ref = Reference(ws, min_col=2, min_row=3, max_row=8)
        cats = Reference(ws, min_col=1, min_row=4, max_row=8)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats)
        
        ws.add_chart(chart, "E3")
        
        # Column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
    
    def _create_slide_details_sheet(self, wb, data: Dict):
        """Create slide-by-slide details sheet"""
        ws = wb.create_sheet("Slide Details")
        
        # Title
        ws['A1'] = "Slide-by-Slide Analysis"
        ws['A1'].font = Font(size=14, bold=True)
        
        # Headers
        headers = ['Slide #', 'Title', 'Duration (s)', 'Coverage %', 'Feedback']
        for i, header in enumerate(headers):
            cell = ws.cell(row=3, column=i + 1, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
        
        # Data
        for i, slide in enumerate(data.get('slide_analysis', [])):
            row = i + 4
            ws.cell(row=row, column=1, value=slide['slide_number'])
            ws.cell(row=row, column=2, value=slide['slide_title'])
            ws.cell(row=row, column=3, value=round(slide['timing']['duration'], 2))
            ws.cell(row=row, column=4, value=round(slide['coverage_score'], 2))
            ws.cell(row=row, column=5, value='; '.join(slide['feedback']))
        
        # Column widths
        ws.column_dimensions['A'].width = 10
        ws.column_dimensions['B'].width = 30
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 50
    
    def _get_grade(self, score: float) -> str:
        """Convert score to grade"""
        if score >= 90: return "A+"
        elif score >= 85: return "A"
        elif score >= 80: return "A-"
        elif score >= 75: return "B+"
        elif score >= 70: return "B"
        else: return "C"
    
    def _get_status(self, score: float) -> str:
        """Get status label"""
        if score >= 80: return "Excellent"
        elif score >= 70: return "Good"
        elif score >= 60: return "Fair"
        else: return "Needs Work"
    
    def generate_csv_export(self, analysis_data: Dict, output_path: str) -> str:
        """Generate CSV export of analysis"""
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            writer.writerow(['Presentation Analysis Export'])
            writer.writerow([])
            
            # Metadata
            writer.writerow(['Presentation Name', analysis_data.get('presentation_name', 'N/A')])
            writer.writerow(['Analysis Date', datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            writer.writerow(['Overall Score', analysis_data['overall_score']])
            writer.writerow(['Grade', analysis_data['detailed_feedback']['grade']])
            writer.writerow([])
            
            # Audio Scores
            writer.writerow(['Audio Delivery Analysis'])
            writer.writerow(['Metric', 'Score'])
            for metric, score in analysis_data['audio_scores'].items():
                writer.writerow([metric.replace('_', ' ').title(), round(score, 2)])
            writer.writerow([])
            
            # PPT Scores
            writer.writerow(['PPT Content Analysis'])
            writer.writerow(['Metric', 'Score'])
            for metric, score in analysis_data['ppt_scores'].items():
                writer.writerow([metric.replace('_', ' ').title(), round(score, 2)])
            writer.writerow([])
            
            # Slide Details
            writer.writerow(['Slide-by-Slide Analysis'])
            writer.writerow(['Slide #', 'Title', 'Duration', 'Coverage %', 'Feedback'])
            for slide in analysis_data.get('slide_analysis', []):
                writer.writerow([
                    slide['slide_number'],
                    slide['slide_title'],
                    round(slide['timing']['duration'], 2),
                    round(slide['coverage_score'], 2),
                    '; '.join(slide['feedback'])
                ])
        
        return output_path