export interface User {
  id: number;
  email: string;
  username: string;
  full_name?: string;
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface Analysis {
  id: number;
  presentation_name: string;
  overall_score: number;
  audio_score: number;
  ppt_score: number;
  pacing_score: number;
  pauses_score: number;
  emphasis_score: number;
  transitions_score: number;
  vocal_variety_score: number;
  content_coverage_score: number;
  accuracy_score: number;
  completeness_score: number;
  relevance_score: number;
  conciseness_score: number;
  visual_appeal_score: number;
  slide_analysis?: SlideAnalysis[];
  detailed_feedback?: DetailedFeedback;
  created_at: string;
  is_archived: boolean;
  pdf_report_path?: string;
}

export interface SlideAnalysis {
  slide_number: number;
  slide_title: string;
  content_summary: string;
  audio_segment: string;
  timing: {
    start: number;
    end: number;
    duration: number;
  };
  coverage_score: number;
  feedback: string[];
}

export interface DetailedFeedback {
  grade: string;
  overall_assessment: string;
  strengths: string[];
  areas_for_improvement: string[];
  recommendations: string[];
}

export interface AnalysisSummary {
  id: number;
  presentation_name: string;
  overall_score: number;
  created_at: string;
  is_archived: boolean;
}