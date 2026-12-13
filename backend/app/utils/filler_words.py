"""
Filler word detection and analysis
"""
import re
from typing import Dict, List, Tuple
from collections import Counter

class FillerWordAnalyzer:
    """Analyze and detect filler words in speech"""
    
    FILLER_WORDS = {
        'um', 'uh', 'umm', 'uhh', 'er', 'err', 'ah', 'ahh',
        'like', 'you know', 'so', 'actually', 'basically', 'literally',
        'right', 'okay', 'ok', 'well', 'just', 'kind of', 'sort of',
        'i mean', 'you see', 'you know what i mean', 'at the end of the day',
        'to be honest', 'honestly', 'obviously', 'clearly'
    }
    
    def __init__(self):
        self.filler_patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns for filler words"""
        patterns = {}
        for word in self.FILLER_WORDS:
            # Word boundaries to avoid matching parts of words
            pattern = r'\b' + re.escape(word) + r'\b'
            patterns[word] = re.compile(pattern, re.IGNORECASE)
        return patterns
    
    def analyze_fillers(self, transcript: str, duration: float = 0) -> Dict:
        """
        Analyze filler words in transcript
        
        Args:
            transcript: Full text transcript
            duration: Total duration in seconds
            
        Returns:
            Dictionary with filler word analysis
        """
        transcript_lower = transcript.lower()
        
        # Count each filler word
        filler_counts = {}
        total_fillers = 0
        
        for word, pattern in self.filler_patterns.items():
            count = len(pattern.findall(transcript_lower))
            if count > 0:
                filler_counts[word] = count
                total_fillers += count
        
        # Calculate statistics
        total_words = len(transcript.split())
        filler_percentage = (total_fillers / total_words * 100) if total_words > 0 else 0
        
        # Fillers per minute
        fillers_per_minute = (total_fillers / duration * 60) if duration > 0 else 0
        
        # Get top fillers
        top_fillers = sorted(filler_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Calculate score (lower fillers = higher score)
        score = self._calculate_filler_score(filler_percentage, fillers_per_minute)
        
        return {
            'total_fillers': total_fillers,
            'filler_percentage': round(filler_percentage, 2),
            'fillers_per_minute': round(fillers_per_minute, 2),
            'filler_counts': filler_counts,
            'top_fillers': top_fillers,
            'score': score,
            'feedback': self._generate_filler_feedback(filler_percentage, fillers_per_minute, top_fillers)
        }
    
    def _calculate_filler_score(self, filler_percentage: float, fillers_per_minute: float) -> float:
        """
        Calculate score based on filler word usage
        
        Excellent: < 1% fillers or < 2 per minute
        Good: < 3% fillers or < 5 per minute
        Fair: < 5% fillers or < 10 per minute
        Poor: > 5% fillers or > 10 per minute
        """
        if filler_percentage < 1 and fillers_per_minute < 2:
            return 95
        elif filler_percentage < 2 and fillers_per_minute < 4:
            return 85
        elif filler_percentage < 3 and fillers_per_minute < 6:
            return 75
        elif filler_percentage < 5 and fillers_per_minute < 10:
            return 65
        else:
            score = max(40, 100 - (filler_percentage * 10))
            return round(score, 2)
    
    def _generate_filler_feedback(self, filler_percentage: float, 
                                  fillers_per_minute: float, 
                                  top_fillers: List[Tuple[str, int]]) -> List[str]:
        """Generate feedback about filler word usage"""
        feedback = []
        
        if filler_percentage < 1:
            feedback.append("Excellent! Very minimal filler word usage.")
        elif filler_percentage < 3:
            feedback.append("Good control of filler words.")
        elif filler_percentage < 5:
            feedback.append("Moderate filler word usage. Try to reduce them for better flow.")
        else:
            feedback.append("High filler word usage detected. Focus on reducing these for more professional delivery.")
        
        if top_fillers:
            top_3 = [f"'{word}' ({count}x)" for word, count in top_fillers[:3]]
            feedback.append(f"Most common fillers: {', '.join(top_3)}")
        
        if fillers_per_minute > 10:
            feedback.append("Try pausing silently instead of using filler words.")
        
        return feedback
    
    def detect_fillers_in_segments(self, segments: List[Dict]) -> List[Dict]:
        """
        Detect filler words in individual segments with timestamps
        
        Args:
            segments: List of transcript segments with timestamps
            
        Returns:
            List of filler word occurrences with timestamps
        """
        filler_occurrences = []
        
        for segment in segments:
            text = segment.get('text', '').lower()
            start_time = segment.get('start', 0)
            
            for word, pattern in self.filler_patterns.items():
                matches = pattern.finditer(text)
                for match in matches:
                    filler_occurrences.append({
                        'word': word,
                        'timestamp': round(start_time, 2),
                        'context': text[max(0, match.start()-20):match.end()+20]
                    })
        
        return filler_occurrences