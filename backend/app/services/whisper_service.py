import whisper
import librosa
import numpy as np
from typing import Dict, List, Tuple
from pydub import AudioSegment
import soundfile as sf

class WhisperService:
    def __init__(self):
        self.model = whisper.load_model("base")
    
    def transcribe_audio(self, audio_path: str) -> Dict:
        """Transcribe audio file using Whisper"""
        result = self.model.transcribe(audio_path, word_timestamps=True)
        return result
    
    def analyze_pacing(self, audio_path: str, transcription: Dict) -> float:
        """Analyze speaking pace and rhythm"""
        segments = transcription.get('segments', [])
        if not segments:
            return 0.0
        
        # Calculate words per minute
        total_words = sum(len(seg['text'].split()) for seg in segments)
        total_duration = segments[-1]['end'] - segments[0]['start']
        wpm = (total_words / total_duration) * 60
        
        # Optimal WPM is around 130-170
        if 130 <= wpm <= 170:
            score = 100
        elif 110 <= wpm < 130 or 170 < wpm <= 190:
            score = 80
        elif 90 <= wpm < 110 or 190 < wpm <= 210:
            score = 60
        else:
            score = 40
        
        return min(100, max(0, score))
    
    def analyze_pauses(self, transcription: Dict) -> float:
        """Analyze strategic pauses"""
        segments = transcription.get('segments', [])
        if len(segments) < 2:
            return 50.0
        
        pauses = []
        for i in range(len(segments) - 1):
            pause_duration = segments[i + 1]['start'] - segments[i]['end']
            if pause_duration > 0:
                pauses.append(pause_duration)
        
        if not pauses:
            return 40.0
        
        # Analyze pause distribution
        avg_pause = np.mean(pauses)
        pause_variance = np.std(pauses)
        
        # Good pauses: 0.3-2 seconds average
        if 0.3 <= avg_pause <= 2.0 and pause_variance < 1.5:
            score = 90
        elif 0.2 <= avg_pause <= 3.0:
            score = 70
        else:
            score = 50
        
        return score
    
    def analyze_emphasis(self, audio_path: str, transcription: Dict) -> float:
        """Analyze keyword emphasis using audio features"""
        try:
            y, sr = librosa.load(audio_path)
            
            # Extract energy and pitch variations
            energy = librosa.feature.rms(y=y)[0]
            pitch = librosa.piptrack(y=y, sr=sr)[0]
            
            # Calculate variation
            energy_var = np.std(energy) / (np.mean(energy) + 1e-6)
            
            # Higher variation indicates better emphasis
            if energy_var > 0.5:
                score = 90
            elif energy_var > 0.3:
                score = 75
            elif energy_var > 0.15:
                score = 60
            else:
                score = 45
            
            return score
        except Exception as e:
            print(f"Error in emphasis analysis: {e}")
            return 50.0
    
    def analyze_transitions(self, transcription: Dict) -> float:
        """Analyze smoothness of transitions"""
        segments = transcription.get('segments', [])
        
        transition_words = [
            'however', 'therefore', 'furthermore', 'moreover', 'additionally',
            'consequently', 'meanwhile', 'next', 'first', 'second', 'finally',
            'in conclusion', 'to summarize', 'moving on', 'now', 'then'
        ]
        
        transition_count = 0
        total_segments = len(segments)
        
        for segment in segments:
            text = segment['text'].lower()
            if any(word in text for word in transition_words):
                transition_count += 1
        
        # Score based on transition word usage
        if total_segments == 0:
            return 50.0
        
        transition_ratio = transition_count / total_segments
        
        if transition_ratio > 0.15:
            score = 90
        elif transition_ratio > 0.1:
            score = 75
        elif transition_ratio > 0.05:
            score = 60
        else:
            score = 45
        
        return score
    
    def analyze_vocal_variety(self, audio_path: str) -> float:
        """Analyze vocal variety and tone"""
        try:
            y, sr = librosa.load(audio_path)
            
            # Extract pitch and energy features
            pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
            pitch_values = []
            
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if not pitch_values:
                return 50.0
            
            # Calculate pitch variation
            pitch_std = np.std(pitch_values)
            pitch_range = np.max(pitch_values) - np.min(pitch_values)
            
            # Normalize score
            if pitch_std > 30 and pitch_range > 100:
                score = 90
            elif pitch_std > 20 and pitch_range > 70:
                score = 75
            elif pitch_std > 10:
                score = 60
            else:
                score = 45
            
            return score
        except Exception as e:
            print(f"Error in vocal variety analysis: {e}")
            return 50.0
    
    def calculate_audio_score(self, scores: Dict[str, float]) -> float:
        """Calculate overall audio score"""
        weights = {
            'pacing': 0.2,
            'pauses': 0.15,
            'emphasis': 0.2,
            'transitions': 0.15,
            'vocal_variety': 0.15,
            'content_coverage': 0.15
        }
        
        total_score = sum(scores.get(key, 0) * weight for key, weight in weights.items())
        return round(total_score, 2)