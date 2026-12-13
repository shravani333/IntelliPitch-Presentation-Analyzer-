import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Layout from '../components/Layout';
import ScoreCard from '../components/ScoreCard';
import { analysisAPI } from '../services/api';
import type { Analysis } from '../types';
import {
  Download,
  ArrowLeft,
  Award,
  Target,
  Lightbulb,
  Clock,
  Mic,
  FileText,
  Activity,
  CheckCircle,
  AlertCircle,
  MessageSquare,
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import toast from 'react-hot-toast';

const AnalysisDetails: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (id) {
      fetchAnalysis(parseInt(id));
    }
  }, [id]);

  const fetchAnalysis = async (analysisId: number) => {
    console.log('Fetching analysis:', analysisId);
    setLoading(true);
    setError(null);
    
    try {
      const response = await analysisAPI.getAnalysis(analysisId);
      console.log('Analysis response:', response.data);
      setAnalysis(response.data);
    } catch (error: any) {
      console.error('Failed to load analysis:', error);
      setError(error.response?.data?.detail || 'Failed to load analysis');
      toast.error('Failed to load analysis');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    if (!analysis) return;

    try {
      const response = await analysisAPI.downloadReport(analysis.id);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${analysis.presentation_name}_report.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Report downloaded');
    } catch (error) {
      console.error('Download error:', error);
      toast.error('Failed to download report');
    }
  };

  // Loading state
  if (loading) {
    return (
      <Layout>
        <div className="flex flex-col items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
          <p className="text-gray-600">Loading analysis...</p>
        </div>
      </Layout>
    );
  }

  // Error state
  if (error || !analysis) {
    return (
      <Layout>
        <div className="flex flex-col items-center justify-center h-64">
          <AlertCircle className="w-16 h-16 text-red-500 mb-4" />
          <h2 className="text-xl font-bold text-gray-900 mb-2">Analysis Not Found</h2>
          <p className="text-gray-600 mb-4">{error || 'The requested analysis could not be loaded.'}</p>
          <button
            onClick={() => navigate('/dashboard')}
            className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
          >
            Back to Dashboard
          </button>
        </div>
      </Layout>
    );
  }

  // Prepare chart data
  const audioData = [
    { name: 'Pacing', value: analysis.pacing_score || 0 },
    { name: 'Pauses', value: analysis.pauses_score || 0 },
    { name: 'Emphasis', value: analysis.emphasis_score || 0 },
    { name: 'Transitions', value: analysis.transitions_score || 0 },
    { name: 'Vocal Variety', value: analysis.vocal_variety_score || 0 },
    { name: 'Coverage', value: analysis.content_coverage_score || 0 },
  ];

  const pptData = [
    { name: 'Accuracy', value: analysis.accuracy_score || 0 },
    { name: 'Completeness', value: analysis.completeness_score || 0 },
    { name: 'Relevance', value: analysis.relevance_score || 0 },
    { name: 'Conciseness', value: analysis.conciseness_score || 0 },
    { name: 'Visual Appeal', value: analysis.visual_appeal_score || 0 },
  ];

  const hasSlideAnalysis = analysis.slide_analysis && Array.isArray(analysis.slide_analysis) && analysis.slide_analysis.length > 0;
  const hasFeedback = analysis.detailed_feedback;

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div className="flex justify-between items-start">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => navigate('/dashboard')}
              className="p-2 hover:bg-gray-100 rounded-md transition"
              title="Back to Dashboard"
            >
              <ArrowLeft className="w-6 h-6" />
            </button>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                {analysis.presentation_name}
              </h1>
              <p className="text-gray-600 mt-1">Detailed Analysis Report</p>
            </div>
          </div>
          
          <button
            onClick={handleDownload}
            className="flex items-center space-x-2 px-6 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition"
          >
            <Download className="w-5 h-5" />
            <span>Download Report</span>
          </button>
        </div>

        {/* Overall Score */}
        <div className="bg-gradient-to-r from-primary-500 to-primary-700 rounded-lg shadow-lg p-8 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-primary-100 text-sm uppercase tracking-wide mb-2">
                Overall Performance
              </p>
              <h2 className="text-5xl font-bold mb-2">
                {analysis.overall_score?.toFixed(1) || 'N/A'}
              </h2>
              <p className="text-xl">
                Grade: {hasFeedback?.grade || 'N/A'}
              </p>
            </div>
            <Award className="w-24 h-24 text-primary-200" />
          </div>
          {hasFeedback && (
            <p className="mt-4 text-primary-50">
              {hasFeedback.overall_assessment}
            </p>
          )}
        </div>

        {/* Main Scores */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <ScoreCard
            title="Audio Delivery"
            score={analysis.audio_score || 0}
            icon={<Mic className="w-5 h-5" />}
            description="Voice modulation, pacing, and delivery quality"
          />
          <ScoreCard
            title="Presentation Content"
            score={analysis.ppt_score || 0}
            icon={<FileText className="w-5 h-5" />}
            description="Slide quality, structure, and visual design"
          />
        </div>

        {/* Feedback Section */}
        {hasFeedback && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Strengths */}
            {hasFeedback.strengths && hasFeedback.strengths.length > 0 && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-green-900 mb-4 flex items-center">
                  <CheckCircle className="w-5 h-5 mr-2" />
                  Strengths
                </h3>
                <ul className="space-y-2">
                  {hasFeedback.strengths.map((strength, index) => (
                    <li key={index} className="flex items-start">
                      <span className="text-green-600 mr-2">✓</span>
                      <span className="text-green-800">{strength}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Areas for Improvement */}
            {hasFeedback.areas_for_improvement && hasFeedback.areas_for_improvement.length > 0 && (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-yellow-900 mb-4 flex items-center">
                  <AlertCircle className="w-5 h-5 mr-2" />
                  Areas for Improvement
                </h3>
                <ul className="space-y-2">
                  {hasFeedback.areas_for_improvement.map((area, index) => (
                    <li key={index} className="flex items-start">
                      <span className="text-yellow-600 mr-2">•</span>
                      <span className="text-yellow-800">{area}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {/* Recommendations */}
        {hasFeedback?.recommendations && hasFeedback.recommendations.length > 0 && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h3 className="text-lg font-bold text-blue-900 mb-4 flex items-center">
              <Lightbulb className="w-5 h-5 mr-2" />
              Recommendations
            </h3>
            <ul className="space-y-3">
              {hasFeedback.recommendations.map((rec, index) => (
                <li key={index} className="flex items-start">
                  <span className="font-bold text-blue-600 mr-3">{index + 1}.</span>
                  <span className="text-blue-800">{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Audio Analysis */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
            <Activity className="w-6 h-6 mr-2 text-primary-600" />
            Audio Delivery Breakdown
          </h3>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={audioData}>
                  <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#3b82f6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="space-y-3">
              {audioData.map((item, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                  <span className="font-medium text-gray-700">{item.name}</span>
                  <div className="flex items-center space-x-3">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-primary-600 h-2 rounded-full"
                        style={{ width: `${item.value}%` }}
                      />
                    </div>
                    <span className="font-bold text-gray-900 w-12 text-right">
                      {item.value.toFixed(0)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* PPT Analysis */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
            <FileText className="w-6 h-6 mr-2 text-primary-600" />
            Presentation Content Breakdown
          </h3>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={pptData}>
                  <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#10b981" />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="space-y-3">
              {pptData.map((item, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                  <span className="font-medium text-gray-700">{item.name}</span>
                  <div className="flex items-center space-x-3">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-green-600 h-2 rounded-full"
                        style={{ width: `${item.value}%` }}
                      />
                    </div>
                    <span className="font-bold text-gray-900 w-12 text-right">
                      {item.value.toFixed(0)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Slide-by-Slide Analysis */}
        {hasSlideAnalysis && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
              <Target className="w-6 h-6 mr-2 text-primary-600" />
              Slide-by-Slide Analysis ({analysis.slide_analysis.length} slides)
            </h3>
            
            <div className="space-y-6">
              {analysis.slide_analysis
                .sort((a, b) => a.slide_number - b.slide_number)
                .map((slide) => (
                <div
                  key={slide.slide_number}
                  className="border-2 border-gray-200 rounded-lg p-5 hover:border-primary-300 transition-colors"
                >
                  {/* Slide Header */}
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex items-start space-x-4 flex-1">
                      {/* Slide Number */}
                      <div className="flex-shrink-0">
                        <div className="flex items-center justify-center w-12 h-12 rounded-full bg-primary-100 text-primary-700 font-bold text-lg">
                          {slide.slide_number}
                        </div>
                      </div>
                      
                      {/* Slide Info */}
                      <div className="flex-1">
                        <h4 className="font-bold text-lg text-gray-900 mb-2">
                          {slide.slide_title}
                        </h4>
                        <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600">
                          <div className="flex items-center">
                            <Clock className="w-4 h-4 mr-1" />
                            <span>{slide.timing.duration.toFixed(1)}s</span>
                          </div>
                          <div className="flex items-center">
                            <MessageSquare className="w-4 h-4 mr-1" />
                            <span>{slide.word_count} words</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    {/* Coverage Badge */}
                    <div className="flex-shrink-0">
                      <span className={`px-4 py-2 rounded-full text-sm font-bold ${
                        slide.coverage_score >= 80 ? 'bg-green-100 text-green-800' :
                        slide.coverage_score >= 60 ? 'bg-blue-100 text-blue-800' :
                        slide.coverage_score >= 40 ? 'bg-yellow-100 text-yellow-800' :
                        'bg-red-100 text-red-800'
                      }`}>
                        {slide.coverage_score.toFixed(0)}% Coverage
                      </span>
                    </div>
                  </div>

                  {/* Progress Bar */}
                  <div className="mb-4">
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className={`h-2 rounded-full ${
                          slide.coverage_score >= 80 ? 'bg-green-500' :
                          slide.coverage_score >= 60 ? 'bg-blue-500' :
                          slide.coverage_score >= 40 ? 'bg-yellow-500' :
                          'bg-red-500'
                        }`}
                        style={{ width: `${slide.coverage_score}%` }}
                      />
                    </div>
                  </div>

                  {/* Matched Keywords */}
                  {slide.matched_keywords && slide.matched_keywords.length > 0 && (
                    <div className="mb-3">
                      <p className="text-xs font-semibold text-gray-600 mb-2">
                        ✓ Covered Topics ({slide.matched_keywords.length}):
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {slide.matched_keywords.slice(0, 10).map((keyword, idx) => (
                          <span 
                            key={idx} 
                            className="px-2 py-1 bg-green-50 text-green-700 text-xs rounded border border-green-200"
                          >
                            {keyword}
                          </span>
                        ))}
                        {slide.matched_keywords.length > 10 && (
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">
                            +{slide.matched_keywords.length - 10} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Missing Keywords */}
                  {slide.missing_keywords && slide.missing_keywords.length > 0 && (
                    <div className="mb-3">
                      <p className="text-xs font-semibold text-gray-600 mb-2">
                        ⚠ Missing Topics ({slide.missing_keywords.length}):
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {slide.missing_keywords.slice(0, 10).map((keyword, idx) => (
                          <span 
                            key={idx} 
                            className="px-2 py-1 bg-red-50 text-red-700 text-xs rounded border border-red-200"
                          >
                            {keyword}
                          </span>
                        ))}
                        {slide.missing_keywords.length > 10 && (
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">
                            +{slide.missing_keywords.length - 10} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Feedback */}
                  {slide.feedback && slide.feedback.length > 0 && (
                    <div className="bg-blue-50 rounded-md p-4 border border-blue-200">
                      <p className="text-sm font-semibold text-blue-900 mb-2">
                        💡 Feedback:
                      </p>
                      <ul className="space-y-1">
                        {slide.feedback.map((fb, idx) => (
                          <li key={idx} className="text-sm text-blue-800">
                            • {fb}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
};

export default AnalysisDetails;