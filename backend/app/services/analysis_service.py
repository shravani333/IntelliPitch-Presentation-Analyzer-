from typing import Dict, List, Tuple
import numpy as np
import re
from collections import Counter
from .whisper_service import WhisperService
from .ppt_service import PPTService
from ..utils.filler_words import FillerWordAnalyzer
from ..utils.rate_analyzer import SpeakingRateAnalyzer
from ..utils.logger import app_logger

class AnalysisService:
    def __init__(self):
        self.whisper_service = WhisperService()
        self.ppt_service = PPTService()
    
    def perform_full_analysis(self, ppt_path: str, audio_path: str) -> Dict:
        """Perform complete presentation analysis with enhanced features"""
        
        app_logger.info(f"Starting analysis for PPT: {ppt_path}, Audio: {audio_path}")
        
        try:
            # Transcribe audio
            app_logger.debug("Transcribing audio...")
            transcription = self.whisper_service.transcribe_audio(audio_path)
            transcription_text = transcription.get('text', '')
            segments = transcription.get('segments', [])
            
            # Parse PPT
            app_logger.debug("Parsing PowerPoint...")
            ppt_data = self.ppt_service.parse_presentation(ppt_path)
            
            # Calculate total duration
            total_duration = segments[-1]['end'] if segments else 0
            app_logger.info(f"total_duration: {total_duration}")
            
            # NEW: Filler word analysis
            app_logger.debug("Analyzing filler words...")
            filler_analyzer = FillerWordAnalyzer()
            filler_analysis = filler_analyzer.analyze_fillers(transcription_text, total_duration)
            filler_occurrences = filler_analyzer.detect_fillers_in_segments(segments)
            
            # NEW: Speaking rate analysis
            app_logger.debug("Analyzing speaking rate...")
            rate_analyzer = SpeakingRateAnalyzer()
            rate_analysis = rate_analyzer.analyze_rate_over_time(segments)
            
            # Audio Analysis
            app_logger.debug("Performing audio analysis...")
            audio_scores = {
                'pacing': self.whisper_service.analyze_pacing(audio_path, transcription),
                'pauses': self.whisper_service.analyze_pauses(transcription),
                'emphasis': self.whisper_service.analyze_emphasis(audio_path, transcription),
                'transitions': self.whisper_service.analyze_transitions(transcription),
                'vocal_variety': self.whisper_service.analyze_vocal_variety(audio_path),
                'content_coverage': self.analyze_content_coverage(ppt_data, transcription),
                'filler_words': filler_analysis['score'],
                'rate_consistency': rate_analysis['score']
            }
            
            audio_score = self.whisper_service.calculate_audio_score(audio_scores)
            
            # PPT Analysis
            app_logger.debug("Performing PPT analysis...")
            ppt_scores = {
                'accuracy': self.ppt_service.analyze_accuracy(ppt_data),
                'completeness': self.ppt_service.analyze_completeness(ppt_data),
                'relevance': self.ppt_service.analyze_relevance(ppt_data, transcription_text),
                'conciseness': self.ppt_service.analyze_conciseness(ppt_data),
                'visual_appeal': self.ppt_service.analyze_visual_appeal(ppt_data)
            }
            
            ppt_score = self.ppt_service.calculate_ppt_score(ppt_scores)
            
            # Overall Score
            overall_score = (audio_score * 0.6 + ppt_score * 0.4)
            
            # IMPROVED: Slide-by-slide analysis with smart mapping
            app_logger.debug("Performing slide-by-slide analysis...")
            slide_analysis = self.perform_intelligent_slide_analysis(ppt_data, transcription)
            
            # Generate detailed feedback
            app_logger.debug("Generating feedback...")
            detailed_feedback = self.generate_feedback(audio_scores, ppt_scores, overall_score)
            
            # Add filler word and rate analysis to feedback
            detailed_feedback['filler_analysis'] = filler_analysis
            detailed_feedback['rate_analysis'] = rate_analysis
            detailed_feedback['filler_occurrences'] = filler_occurrences
            
            app_logger.info(f"Analysis completed successfully. Overall score: {overall_score}")
            
            return {
                'overall_score': round(overall_score, 2),
                'audio_score': audio_score,
                'ppt_score': ppt_score,
                'audio_scores': audio_scores,
                'ppt_scores': ppt_scores,
                'transcription': transcription_text,
                'slide_analysis': slide_analysis,
                'detailed_feedback': detailed_feedback,
                'total_duration': total_duration,
                'word_count': len(transcription_text.split())
            }
        
        except Exception as e:
            app_logger.error(f"Analysis failed: {str(e)}", exc_info=True)
            raise
    
    def perform_intelligent_slide_analysis(self, ppt_data: Dict, transcription: Dict) -> List[Dict]:
        """
        Perform intelligent slide-by-slide analysis with content-based mapping
        """
        slides = ppt_data.get('slides', [])
        segments = transcription.get('segments', [])
        
        # Add null checks
        if not slides or slides is None:
            app_logger.warning("No slides found in PPT data")
            return []
        
        if not segments or segments is None:
            app_logger.warning("No segments found in transcription")
            return []
        
        if not isinstance(slides, list):
            app_logger.error(f"Slides is not a list: {type(slides)}")
            return []
        
        if not isinstance(segments, list):
            app_logger.error(f"Segments is not a list: {type(segments)}")
            return []
        
        try:
            # Step 1: Extract keywords from each slide
            slide_keywords = self._extract_slide_keywords(slides)
            
            # Step 2: Map segments to slides based on content similarity
            slide_segment_mapping = self._map_segments_to_slides(segments, slide_keywords)
            app_logger.error(f"slide_segment_mapping: {slide_segment_mapping}")
            
            # Step 3: Analyze each slide individually
            slide_analyses = []
            
            for slide_idx, slide in enumerate(slides):
                try:
                    slide_segments = slide_segment_mapping.get(slide_idx, [])
                    app_logger.error(f"slide_segments: {slide_segments}")
                    
                    # Get timing information
                    if slide_segments and len(slide_segments) > 0:
                        start_time = min(seg.get('start', 0) for seg in slide_segments)
                        end_time = max(seg.get('end', 0) for seg in slide_segments)
                        duration = end_time - start_time
                        
                        app_logger.error(f"start_time: {start_time}")
                        app_logger.error(f"end_time: {end_time}")
                        app_logger.error(f"duration: {str(duration)}")
                     
                    else:
                        # No speech found for this slide
                        start_time = 0
                        end_time = 0
                        duration = 0
                    
                    # Combine spoken text for this slide
                    spoken_text = ' '.join([seg.get('text', '') for seg in slide_segments])
                    
                    # Analyze coverage for this specific slide
                    coverage_analysis = self._analyze_slide_coverage(
                        slide,
                        spoken_text,
                        slide_keywords[slide_idx] if slide_idx < len(slide_keywords) else set()
                    )
                    
                    # Generate specific feedback for this slide
                    feedback = self._generate_slide_feedback(
                        slide,
                        coverage_analysis,
                        duration,
                        len(slide_segments)
                    )
                    
                    slide_analyses.append({
                        'slide_number': slide_idx + 1,
                        'slide_title': slide.get('title', f'Slide {slide_idx + 1}'),
                        'content_summary': (slide.get('content', '')[:200] + '...' 
                                          if len(slide.get('content', '')) > 200 
                                          else slide.get('content', '')),
                        'audio_segment': (spoken_text[:200] + '...' 
                                        if len(spoken_text) > 200 
                                        else spoken_text),
                        'timing': {
                            'start': round(start_time, 2),
                            'end': round(end_time, 2),
                            'duration': round(duration, 2)
                        },
                        'coverage_score': coverage_analysis.get('coverage_score', 0),
                        'matched_keywords': coverage_analysis.get('matched_keywords', []),
                        'missing_keywords': coverage_analysis.get('missing_keywords', []),
                        'word_count': len(spoken_text.split()) if spoken_text else 0,
                        'segment_count': len(slide_segments),
                        'feedback': feedback
                    })
                except Exception as e:
                    app_logger.error(f"Error analyzing slide {slide_idx + 1}: {str(e)}", exc_info=True)
                    # Add placeholder for failed slide
                    slide_analyses.append({
                        'slide_number': slide_idx + 1,
                        'slide_title': slide.get('title', f'Slide {slide_idx + 1}'),
                        'content_summary': '',
                        'audio_segment': '',
                        'timing': {'start': 0, 'end': 0, 'duration': 0},
                        'coverage_score': 0,
                        'matched_keywords': [],
                        'missing_keywords': [],
                        'word_count': 0,
                        'segment_count': 0,
                        'feedback': ['Error analyzing this slide']
                    })
            
            return slide_analyses
        
        except Exception as e:
            app_logger.error(f"Error in slide analysis: {str(e)}", exc_info=True)
            return []
            
    def _map_segments_to_slides(
        self, 
        segments: List[Dict], 
        slide_keywords: List[set]
    ) -> Dict[int, List[Dict]]:
        """
        Intelligently map speech segments to slides based on keyword matching
        """
        slide_segment_mapping = {i: [] for i in range(len(slide_keywords))}
        
        # Track which slide we're likely on
        current_slide_estimate = 0
        
        for segment in segments:
            segment_text = segment['text'].lower()
            segment_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', segment_text))
            
            # Calculate similarity with each slide
            similarities = []
            for slide_idx, keywords in enumerate(slide_keywords):
                if not keywords:
                    similarity = 0
                else:
                    # Jaccard similarity
                    intersection = segment_words & keywords
                    union = segment_words | keywords
                    similarity = len(intersection) / len(union) if union else 0
                
                similarities.append(similarity)
            
            # Find best matching slide
            if max(similarities) > 0:
                best_slide = similarities.index(max(similarities))
            else:
                # No clear match, use position-based estimate
                # Assume linear progression through slides
                total_duration = segments[-1]['end']
                progress = segment['start'] / total_duration
                best_slide = min(
                    int(progress * len(slide_keywords)),
                    len(slide_keywords) - 1
                )
            
            # Add segment to best matching slide
            slide_segment_mapping[best_slide].append(segment)
            current_slide_estimate = best_slide
        
        return slide_segment_mapping
    
    def _analyze_slide_coverage(
        self,
        slide: Dict,
        spoken_text: str,
        slide_keywords: set
    ) -> Dict:
        """
        Analyze how well the speech covers this specific slide
        """
        if not spoken_text:
            return {
                'coverage_score': 0,
                'matched_keywords': [],
                'missing_keywords': list(slide_keywords),
                'extra_keywords': []
            }
        
        # Extract keywords from spoken text
        spoken_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', spoken_text.lower()))
        
        # Find matches
        matched = spoken_words & slide_keywords
        missing = slide_keywords - spoken_words
        extra = spoken_words - slide_keywords
        
        # Calculate coverage score
        if slide_keywords:
            coverage_score = (len(matched) / len(slide_keywords)) * 100
        else:
            coverage_score = 100  # Empty slide
        
        return {
            'coverage_score': round(coverage_score, 2),
            'matched_keywords': list(matched)[:10],  # Top 10
            'missing_keywords': list(missing)[:10],   # Top 10
            'extra_keywords': list(extra)[:5]         # Top 5
        }
    
    def _generate_slide_feedback(
        self,
        slide: Dict,
        coverage_analysis: Dict,
        duration: float,
        segment_count: int
    ) -> List[str]:
        """
        Generate specific, varied feedback for each slide
        """
        feedback = []
        
        coverage = coverage_analysis['coverage_score']
        missing = coverage_analysis['missing_keywords']
        word_count = coverage_analysis.get('word_count', 0)
        
        # Coverage feedback (varies by slide)
        if coverage >= 85:
            feedback.append(f"Excellent coverage - {coverage:.0f}% of slide content discussed")
        elif coverage >= 70:
            feedback.append(f"Good coverage - {coverage:.0f}% of content addressed")
        elif coverage >= 50:
            feedback.append(f"Moderate coverage - {coverage:.0f}% covered, consider elaborating more")
            if missing:
                feedback.append(f"Missing topics: {', '.join(missing[:3])}")
        else:
            feedback.append(f"Low coverage - only {coverage:.0f}% of slide discussed")
            if missing:
                feedback.append(f"Key missing points: {', '.join(missing[:3])}")
        
        # Duration feedback (varies by slide complexity)
        slide_content_length = len(slide['content'])
        expected_duration = max(30, slide_content_length / 10)  # ~10 chars per second
        
        if duration > 0:
            if duration < expected_duration * 0.5:
                feedback.append(f"Rushed through slide - spent only {duration:.0f}s, consider {expected_duration:.0f}s+")
            elif duration > expected_duration * 2:
                feedback.append(f"Spent {duration:.0f}s on slide - may be too long, consider condensing")
            # If duration is good, don't mention it (avoid repetitive feedback)
        else:
            feedback.append("No speech detected for this slide - was it skipped?")
        
        # Bullet point coverage
        bullet_count = len(slide.get('bullet_points', []))
        if bullet_count > 0 and segment_count > 0:
            if segment_count < bullet_count:
                feedback.append(f"Slide has {bullet_count} points but only {segment_count} discussed")
        
        # Slide-specific issues
        if slide['text_length'] > 300:
            feedback.append("Slide has heavy text - audience may struggle to read while listening")
        
        if slide['image_count'] == 0 and slide_content_length > 200:
            feedback.append("Consider adding visuals to break up text-heavy content")
        
        # Ensure at least one feedback item
        if not feedback:
            feedback.append("Adequate coverage of slide content")
        
        # Limit to top 4 most important feedback items
        return feedback[:4]
    
    def analyze_content_coverage(self, ppt_data: Dict, transcription: Dict) -> float:
        """Analyze how well the speech covers the PPT content"""
        slides = ppt_data['slides']
        transcription_text = transcription.get('text', '').lower()
        
        coverage_scores = []
        for slide in slides:
            slide_content = slide['content'].lower()
            slide_words = set(slide_content.split())
            
            # Remove common words
            slide_words = {w for w in slide_words if len(w) > 3}
            
            if not slide_words:
                continue
            
            covered_words = sum(1 for word in slide_words if word in transcription_text)
            coverage = (covered_words / len(slide_words)) * 100 if slide_words else 0
            coverage_scores.append(coverage)
        
        return round(np.mean(coverage_scores), 2) if coverage_scores else 50.0
    
    def generate_feedback(self, audio_scores: Dict, ppt_scores: Dict, overall_score: float) -> Dict:
        """Generate detailed feedback"""
        grade = self.get_grade(overall_score)
        
        strengths = []
        improvements = []
        
        # Audio feedback
        if audio_scores['pacing'] >= 80:
            strengths.append("Excellent pacing and rhythm")
        elif audio_scores['pacing'] < 60:
            improvements.append("Work on maintaining consistent pacing")
        
        if audio_scores['vocal_variety'] >= 80:
            strengths.append("Great vocal variety and expressiveness")
        elif audio_scores['vocal_variety'] < 60:
            improvements.append("Try to vary your tone and pitch more")
        
        if audio_scores['pauses'] >= 80:
            strengths.append("Effective use of strategic pauses")
        elif audio_scores['pauses'] < 60:
            improvements.append("Use more strategic pauses for emphasis")
        
        if audio_scores.get('filler_words', 50) >= 80:
            strengths.append("Minimal filler word usage")
        elif audio_scores.get('filler_words', 50) < 60:
            improvements.append("Reduce filler words (um, uh, like)")
        
        # PPT feedback
        if ppt_scores['visual_appeal'] >= 80:
            strengths.append("Visually appealing presentation design")
        elif ppt_scores['visual_appeal'] < 60:
            improvements.append("Enhance visual elements and layout")
        
        if ppt_scores['conciseness'] >= 80:
            strengths.append("Well-balanced and concise content")
        elif ppt_scores['conciseness'] < 60:
            improvements.append("Simplify slides and reduce text")
        
        return {
            'grade': grade,
            'overall_assessment': self.get_assessment(overall_score),
            'strengths': strengths,
            'areas_for_improvement': improvements,
            'recommendations': self.get_recommendations(overall_score, audio_scores, ppt_scores)
        }
    
    def get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A+"
        elif score >= 85:
            return "A"
        elif score >= 80:
            return "A-"
        elif score >= 75:
            return "B+"
        elif score >= 70:
            return "B"
        elif score >= 65:
            return "B-"
        elif score >= 60:
            return "C+"
        elif score >= 55:
            return "C"
        else:
            return "D"
    
    def get_assessment(self, score: float) -> str:
        """Get overall assessment"""
        if score >= 85:
            return "Excellent presentation! Your delivery and content are outstanding."
        elif score >= 75:
            return "Very good presentation with strong delivery and well-structured content."
        elif score >= 65:
            return "Good presentation with room for improvement in some areas."
        elif score >= 55:
            return "Satisfactory presentation. Focus on key areas for enhancement."
        else:
            return "Needs significant improvement. Review feedback carefully."
    
    def get_recommendations(self, overall_score: float, audio_scores: Dict, ppt_scores: Dict) -> List[str]:
        """Generate specific recommendations"""
        recommendations = []
        
        # Find lowest scoring areas
        all_scores = {**audio_scores, **ppt_scores}
        sorted_scores = sorted(all_scores.items(), key=lambda x: x[1])
        
        for metric, score in sorted_scores[:3]:
            if score < 70:
                recommendations.append(self.get_metric_recommendation(metric))
        
        return recommendations
    
    def get_metric_recommendation(self, metric: str) -> str:
        """Get specific recommendation for a metric"""
        recommendations_map = {
            'pacing': "Practice maintaining a steady pace of 130-170 words per minute",
            'pauses': "Use 0.5-2 second pauses after key points for emphasis",
            'emphasis': "Stress important keywords by varying your volume and pitch",
            'transitions': "Use transition phrases like 'moving on', 'next', 'in conclusion'",
            'vocal_variety': "Vary your pitch and tone to maintain audience engagement",
            'content_coverage': "Ensure you discuss all key points from your slides",
            'accuracy': "Double-check facts and spelling in your presentation",
            'completeness': "Include introduction, main content, and conclusion slides",
            'relevance': "Align your speech more closely with slide content",
            'conciseness': "Keep slides focused with 3-6 bullet points each",
            'visual_appeal': "Add relevant images and maintain consistent design",
            'filler_words': "Eliminate filler words by pausing silently instead",
            'rate_consistency': "Maintain more consistent speaking rate throughout"
        }
        
        return recommendations_map.get(metric, "Focus on improving this aspect")
    
    def _validate_slide_numbers(self, slides: List[Dict]) -> List[Dict]:
        """
        Ensure slides are numbered sequentially starting from 1
        """
        validated_slides = []
        
        for idx, slide in enumerate(slides):
            # Force sequential numbering
            slide_copy = slide.copy()
            slide_copy['slide_number'] = idx + 1
            
            # Ensure title exists
            if not slide_copy.get('title') or not slide_copy['title'].strip():
                slide_copy['title'] = f'Slide {idx + 1}'
            
            validated_slides.append(slide_copy)
        
        app_logger.debug(f"Validated {len(validated_slides)} slides with sequential numbering")
        
        return validated_slides
    
    def _extract_slide_keywords(self, slides: List[Dict]) -> List[set]:
        """
        Extract meaningful keywords from each slide
        """
        if not slides or slides is None:
            return []
        
        slide_keywords = []
        
        for slide in slides:
            if slide is None:
                slide_keywords.append(set())
                continue
                
            keywords = set()
            
            try:
                # Get all text from slide
                title = slide.get('title', '')
                content = slide.get('content', '')
                text = f"{title} {content}"
                
                # Extract different types of keywords
                
                # 1. Numbers and statistics (very important)
                numbers = re.findall(r'\b\d+(?:\.\d+)?%?\b', text)
                keywords.update(numbers)
                
                # 2. Capitalized words (proper nouns, acronyms)
                capitalized = re.findall(r'\b[A-Z][A-Z]+\b', text)
                keywords.update([w.lower() for w in capitalized])
                
                # 3. Content words (nouns, important terms)
                stop_words = {
                    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at',
                    'to', 'for', 'of', 'with', 'by', 'from', 'is', 'are',
                    'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
                    'do', 'does', 'did', 'will', 'would', 'could', 'should',
                    'this', 'that', 'these', 'those', 'it', 'its', 'can', 'may'
                }
                
                words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
                content_words = [w for w in words if w not in stop_words]
                keywords.update(content_words)
                
                # 4. Bullet point keywords
                bullets = slide.get('bullet_points', [])
                if bullets:
                    for bullet in bullets:
                        if bullet:
                            bullet_words = re.findall(r'\b[a-zA-Z]{4,}\b', bullet.lower())
                            bullet_keywords = [w for w in bullet_words if w not in stop_words]
                            keywords.update(bullet_keywords)
            
            except Exception as e:
                print(f"Error extracting keywords: {e}")
            
            slide_keywords.append(keywords)
        
        return slide_keywords