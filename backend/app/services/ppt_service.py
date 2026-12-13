from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from typing import Dict, List
import re

class PPTService:
    
    def parse_presentation(self, ppt_path: str) -> Dict:
        """Parse PowerPoint presentation with sequential slide numbering"""
        try:
            prs = Presentation(ppt_path)
        except Exception as e:
            print(f"Error loading presentation: {e}")
            return {
                'total_slides': 0,
                'slides': []
            }
        
        slides_data = []
        for idx, slide in enumerate(prs.slides):
            try:
                # Use idx + 1 for sequential numbering: 1, 2, 3, 4...
                slide_number = idx + 1
                
                slide_data = {
                    'slide_number': slide_number,
                    'title': self._get_slide_title(slide, slide_number),
                    'content': self._get_slide_content(slide),
                    'notes': self._get_slide_notes(slide),
                    'image_count': self._count_images(slide),
                    'text_length': 0,
                    'bullet_points': []
                }
                
                # Extract bullet points
                slide_data['bullet_points'] = self._extract_bullets(slide)
                slide_data['text_length'] = len(slide_data['content'])
                
                slides_data.append(slide_data)
            except Exception as e:
                print(f"Error parsing slide {idx + 1}: {e}")
                continue
        
        return {
            'total_slides': len(slides_data),
            'slides': slides_data
        }
    
    
    def _get_slide_title(self, slide, slide_number: int) -> str:
        """Extract slide title with proper fallback"""
        try:
            if slide.shapes.title and slide.shapes.title.text:
                title = slide.shapes.title.text.strip()
                if title:
                    return title
        except:
            pass
        
        # Fallback to generic title
        return f"Slide {slide_number}"
    
    def _get_slide_content(self, slide) -> str:
        """Extract all text content from slide"""
        content = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                text = shape.text.strip()
                if text:
                    content.append(text)
        return " ".join(content)
    
    def _get_slide_notes(self, slide) -> str:
        """Extract speaker notes"""
        try:
            if slide.has_notes_slide:
                notes_slide = slide.notes_slide
                text_frame = notes_slide.notes_text_frame
                if text_frame and text_frame.text:
                    return text_frame.text.strip()
        except:
            pass
        return ""
    
    def _count_images(self, slide) -> int:
        """Count images in slide"""
        count = 0
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                count += 1
        return count
    
    def _extract_bullets(self, slide) -> List[str]:
        """Extract bullet points"""
        bullets = []
        for shape in slide.shapes:
            if hasattr(shape, "text_frame"):
                for paragraph in shape.text_frame.paragraphs:
                    text = paragraph.text.strip()
                    if text and text not in bullets:  # Avoid duplicates
                        bullets.append(text)
        return bullets
    
    # Rest of the methods remain the same...
    def analyze_accuracy(self, ppt_data: Dict) -> float:
        """Analyze content accuracy (basic checks)"""
        slides = ppt_data['slides']
        
        total_words = 0
        for slide in slides:
            words = slide['content'].split()
            total_words += len(words)
        
        if total_words > 50:
            score = 85
        else:
            score = 70
        
        return score
    
    def analyze_completeness(self, ppt_data: Dict) -> float:
        """Analyze if presentation is complete"""
        slides = ppt_data['slides']
        total_slides = ppt_data['total_slides']
        
        has_title_slide = any('title' in s['title'].lower() or s['slide_number'] == 1 for s in slides)
        has_conclusion = any('conclusion' in s['title'].lower() or 'thank' in s['content'].lower() 
                            for s in slides[-3:] if slides)
        
        score = 60
        if total_slides >= 5:
            score += 10
        if total_slides >= 10:
            score += 10
        if has_title_slide:
            score += 10
        if has_conclusion:
            score += 10
        
        return min(100, score)
    
    def analyze_relevance(self, ppt_data: Dict, transcription_text: str) -> float:
        """Analyze content relevance between PPT and speech"""
        slides = ppt_data['slides']
        
        ppt_text = " ".join([s['content'] for s in slides]).lower()
        ppt_words = set(re.findall(r'\w+', ppt_text))
        
        trans_words = set(re.findall(r'\w+', transcription_text.lower()))
        
        if not ppt_words or not trans_words:
            return 50.0
        
        common_words = ppt_words.intersection(trans_words)
        relevance_ratio = len(common_words) / len(ppt_words)
        
        score = min(100, relevance_ratio * 100 * 1.2)
        return round(score, 2)
    
    def analyze_conciseness(self, ppt_data: Dict) -> float:
        """Analyze if content is concise"""
        slides = ppt_data['slides']
        
        total_text_length = sum(s['text_length'] for s in slides)
        avg_text_per_slide = total_text_length / len(slides) if slides else 0
        
        if 50 <= avg_text_per_slide <= 150:
            score = 95
        elif 30 <= avg_text_per_slide < 50 or 150 < avg_text_per_slide <= 200:
            score = 80
        elif avg_text_per_slide < 30 or 200 < avg_text_per_slide <= 300:
            score = 65
        else:
            score = 50
        
        return score
    
    def analyze_visual_appeal(self, ppt_data: Dict) -> float:
        """Analyze visual appeal"""
        slides = ppt_data['slides']
        
        total_images = sum(s['image_count'] for s in slides)
        slides_with_images = sum(1 for s in slides if s['image_count'] > 0)
        
        score = 60
        
        if slides_with_images / len(slides) > 0.5:
            score += 20
        elif slides_with_images / len(slides) > 0.3:
            score += 10
        
        avg_bullets = sum(len(s['bullet_points']) for s in slides) / len(slides)
        if 3 <= avg_bullets <= 6:
            score += 20
        elif 2 <= avg_bullets < 3 or 6 < avg_bullets <= 8:
            score += 10
        
        return min(100, score)
    
    def calculate_ppt_score(self, scores: Dict[str, float]) -> float:
        """Calculate overall PPT score"""
        weights = {
            'accuracy': 0.25,
            'completeness': 0.20,
            'relevance': 0.20,
            'conciseness': 0.20,
            'visual_appeal': 0.15
        }
        
        total_score = sum(scores.get(key, 0) * weight for key, weight in weights.items())
        return round(total_score, 2)