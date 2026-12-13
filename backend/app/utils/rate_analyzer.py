"""
Speaking rate analysis over time
"""
from typing import Dict, List
import numpy as np

class SpeakingRateAnalyzer:
    """Analyze speaking rate variations over time"""
    
    def __init__(self):
        self.optimal_wpm = 150  # Optimal words per minute
        self.min_wpm = 130
        self.max_wpm = 170
    
    def analyze_rate_over_time(self, segments: List[Dict]) -> Dict:
        """
        Analyze speaking rate variation throughout presentation
        
        Args:
            segments: List of transcript segments with timestamps
            
        Returns:
            Dictionary with rate analysis and timeline data
        """
        if not segments:
            return {
                'timeline': [],
                'average_wpm': 0,
                'min_wpm': 0,
                'max_wpm': 0,
                'variability': 0,
                'score': 50,
                'feedback': ["No speech detected"]
            }
        
        timeline = []
        wpm_values = []
        
        for segment in segments:
            text = segment.get('text', '')
            start = segment.get('start', 0)
            end = segment.get('end', 0)
            duration = end - start
            
            if duration > 0:
                words = len(text.split())
                wpm = (words / duration) * 60
                
                timeline.append({
                    'timestamp': round((start + end) / 2, 2),  # Midpoint
                    'wpm': round(wpm, 2),
                    'text_preview': text[:50] + '...' if len(text) > 50 else text
                })
                wpm_values.append(wpm)
        
        if not wpm_values:
            return {
                'timeline': [],
                'average_wpm': 0,
                'min_wpm': 0,
                'max_wpm': 0,
                'variability': 0,
                'score': 50,
                'feedback': ["Unable to calculate speaking rate"]
            }
        
        # Calculate statistics
        avg_wpm = np.mean(wpm_values)
        min_wpm = np.min(wpm_values)
        max_wpm = np.max(wpm_values)
        std_wpm = np.std(wpm_values)
        
        # Variability score (lower is better for consistency)
        variability = (std_wpm / avg_wpm) * 100 if avg_wpm > 0 else 100
        
        # Calculate score
        score = self._calculate_rate_score(avg_wpm, variability)
        
        # Generate feedback
        feedback = self._generate_rate_feedback(avg_wpm, min_wpm, max_wpm, variability)
        
        return {
            'timeline': timeline,
            'average_wpm': round(avg_wpm, 2),
            'min_wpm': round(min_wpm, 2),
            'max_wpm': round(max_wpm, 2),
            'std_wpm': round(std_wpm, 2),
            'variability': round(variability, 2),
            'score': score,
            'feedback': feedback
        }
    
    def _calculate_rate_score(self, avg_wpm: float, variability: float) -> float:
        """Calculate score based on speaking rate"""
        # Check if average is in optimal range
        if self.min_wpm <= avg_wpm <= self.max_wpm:
            base_score = 100
        elif 110 <= avg_wpm < self.min_wpm or self.max_wpm < avg_wpm <= 190:
            base_score = 85
        elif 90 <= avg_wpm < 110 or 190 < avg_wpm <= 210:
            base_score = 70
        else:
            base_score = 50
        
        # Penalize high variability
        if variability < 15:
            variability_penalty = 0
        elif variability < 25:
            variability_penalty = 10
        elif variability < 35:
            variability_penalty = 20
        else:
            variability_penalty = 30
        
        final_score = max(40, base_score - variability_penalty)
        return round(final_score, 2)
    
    def _generate_rate_feedback(self, avg_wpm: float, min_wpm: float, 
                                max_wpm: float, variability: float) -> List[str]:
        """Generate feedback about speaking rate"""
        feedback = []
        
        # Average rate feedback
        if self.min_wpm <= avg_wpm <= self.max_wpm:
            feedback.append(f"Excellent average pace at {avg_wpm:.0f} WPM")
        elif avg_wpm < self.min_wpm:
            feedback.append(f"Speaking a bit slow at {avg_wpm:.0f} WPM. Try to speed up slightly.")
        else:
            feedback.append(f"Speaking a bit fast at {avg_wpm:.0f} WPM. Try to slow down slightly.")
        
        # Variability feedback
        if variability < 15:
            feedback.append("Very consistent speaking rate throughout")
        elif variability < 25:
            feedback.append("Good consistency in speaking rate")
        elif variability < 35:
            feedback.append("Moderate variation in speaking rate - try to be more consistent")
        else:
            feedback.append("High variation in speaking rate - work on maintaining steady pace")
        
        # Range feedback
        rate_range = max_wpm - min_wpm
        if rate_range > 100:
            feedback.append(f"Wide range ({min_wpm:.0f}-{max_wpm:.0f} WPM). Practice maintaining consistent pace.")
        
        return feedback