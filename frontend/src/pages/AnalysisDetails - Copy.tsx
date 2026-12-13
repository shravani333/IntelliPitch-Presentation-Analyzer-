import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Layout from '../components/Layout';
import ScoreCard from '../components/ScoreCard';
import TranscriptViewer from '../components/TranscriptViewer';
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
  FileDown,
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import toast from 'react-hot-toast';

const AnalysisDetails: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [showTranscript, setShowTranscript] = useState(false);
  const [transcriptText, setTranscriptText] = useState<string>('');
  const [loadingTranscript, setLoadingTranscript] = useState(false);

  useEffect(() => {
    if (id) {
      fetchAnalysis(parseInt(id));
    }
  }, [id]);

  const fetchAnalysis = async (analysisId: number) => {
    try {
      const response = await analysisAPI.getAnalysis(analysisId);
      setAnalysis(response.data);
    } catch (error) {
      toast.error('Failed to load analysis');
      navigate('/dashboard');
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
      toast.error('Failed to download report');
    }
  };

  const handleDownloadTranscript = async () => {
    if (!analysis) return;

    try {
      const response = await analysisAPI.downloadTranscript(analysis.id);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${analysis.presentation_name}_transcript.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Transcript downloaded');
    } catch (error) {
      toast.error('Failed to download transcript');
    }
  };

  const handleViewTranscript = async () => {
    if (!analysis) return;

    if (showTranscript) {
      setShowTranscript(false);
      return;
    }

    setLoadingTranscript(true);
    try {
      const response = await analysisAPI.getTranscriptText(analysis.id);
      setTranscriptText(response.data.transcript);
      setShowTranscript(true);
    } catch (error) {
      toast.error('Failed to load transcript');
    } finally {
      setLoadingTranscript(false);
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </Layout>
    );
  }

  if (!analysis) {
    return <Layout><div>Analysis not found</div></Layout>;
  }

  const audioData = [
    { name: 'Pacing', value: analysis.pacing_score },
    { name: 'Pauses', value: analysis.pauses_score },
    { name: 'Emphasis', value: analysis.emphasis_score },
    { name: 'Transitions', value: analysis.transitions_score },
    { name: 'Vocal Variety', value: analysis.vocal_variety_score },
    { name: 'Coverage', value: analysis.content_coverage_score },
  ];

  const pptData = [
    { name: 'Accuracy', value: analysis.accuracy_score },
    { name: 'Completeness', value: analysis.completeness_score },
    { name: 'Relevance', value: analysis.relevance_score },
    { name: 'Conciseness', value: analysis.conciseness_score },
    { name: 'Visual Appeal', value: analysis.visual_appeal_score },
  ];

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div className="flex justify-between items-start">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => navigate('/dashboard')}
              className="p-2 hover:bg-gray-100 rounded-md transition"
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
          <div className="flex space-x-3">
            <button
              onClick={handleViewTranscript}
              disabled={loadingTranscript}
              className="flex items-center space-x-2 px-6 py-3 bg-green-600 text-white rounded-md hover:bg-green-700 transition disabled:opacity-50"
            >
              <FileText className="w-5 h-5" />
              <span>{loadingTranscript ? 'Loading...' : showTranscript ? 'Hide Transcript' : 'View Transcript'}</span>
            </button>
            <button
              onClick={handleDownloadTranscript}
              className="flex items-center space-x-2 px-6 py-3 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition"
            >
              <FileDown className="w-5 h-5" />
              <span>Download Transcript</span>
            </button>
            <button
              onClick={handleDownload}
              className="flex items-center space-x-2 px-6 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition"
            >
              <Download className="w-5 h-5" />
              <span>Download Report</span>
            </button>
          </div>
        </div>

        {/* Overall Score */}
        <div className="bg-gradient-to-r from-primary-500 to-primary-700 rounded-lg shadow-lg p-8 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-primary-100 text-sm uppercase tracking-wide mb-2">
                Overall Performance
              </p>
              <h2 className="text-5xl font-bold mb-2">{analysis.overall_score.toFixed(1)}</h2>
              <p className="text-xl">Grade: {analysis.detailed_feedback?.grade}</p>
            </div>
            <Award className="w-24 h-24 text-primary-200" />
          </div>
          <p className="mt-4 text-primary-50">
            {analysis.detailed_feedback?.overall_assessment}
          </p>
        </div>

        {/* Transcript Section */}
        {showTranscript && transcriptText && (
          <TranscriptViewer
            transcript={transcriptText}
            presentationName={analysis.presentation_name}
            onDownload={handleDownloadTranscript}
          />
        )}

        {/* Main Scores */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <ScoreCard
            title="Audio Delivery"
            score={analysis.audio_score}
            icon={<Mic className="w-5 h-5" />}
            description="Voice modulation, pacing, and delivery quality"
          />
          <ScoreCard
            title="Presentation Content"
            score={analysis.ppt_score}
            icon={<FileText className="w-5 h-5" />}
            description="Slide quality, structure, and visual design"
          />
        </div>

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

        {/* Feedback Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Strengths */}
          {analysis.detailed_feedback?.strengths && analysis.detailed_feedback.strengths.length > 0 && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-6">
              <h3 className="text-lg font-bold text-green-900 mb-4 flex items-center">
                <CheckCircle className="w-5 h-5 mr-2" />
                Strengths
              </h3>
              <ul className="space-y-2">
                {analysis.detailed_feedback.strengths.map((strength, index) => (
                  <li key={index} className="flex items-start">
                    <span className="text-green-600 mr-2">✓</span>
                    <span className="text-green-800">{strength}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Areas for Improvement */}
          {analysis.detailed_feedback?.areas_for_improvement && 
           analysis.detailed_feedback.areas_for_improvement.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
              <h3 className="text-lg font-bold text-yellow-900 mb-4 flex items-center">
                <AlertCircle className="w-5 h-5 mr-2" />
                Areas for Improvement
              </h3>
              <ul className="space-y-2">
                {analysis.detailed_feedback.areas_for_improvement.map((area, index) => (
                  <li key={index} className="flex items-start">
                    <span className="text-yellow-600 mr-2">•</span>
                    <span className="text-yellow-800">{area}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Recommendations */}
        {analysis.detailed_feedback?.recommendations && 
         analysis.detailed_feedback.recommendations.length > 0 && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h3 className="text-lg font-bold text-blue-900 mb-4 flex items-center">
              <Lightbulb className="w-5 h-5 mr-2" />
              Recommendations
            </h3>
            <ul className="space-y-3">
              {analysis.detailed_feedback.recommendations.map((rec, index) => (
                <li key={index} className="flex items-start">
                  <span className="font-bold text-blue-600 mr-3">{index + 1}.</span>
                  <span className="text-blue-800">{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Slide Analysis */}
        {analysis.slide_analysis && analysis.slide_analysis.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
              <Target className="w-6 h-6 mr-2 text-primary-600" />
              Slide-by-Slide Analysis
            </h3>
            <div className="space-y-4">
              {analysis.slide_analysis.map((slide) => (
                <div key={slide.slide_number} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-3">
                    <h4 className="font-bold text-gray-900">
                      Slide {slide.slide_number}: {slide.slide_title}
                    </h4>
                    <div className="flex items-center space-x-4">
                      <div className="flex items-center text-sm text-gray-600">
                        <Clock className="w-4 h-4 mr-1" />
                        {slide.timing.duration.toFixed(1)}s
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                        slide.coverage_score >= 70 ? 'bg-green-100 text-green-800' :
                        slide.coverage_score >= 50 ? 'bg-yellow-100 text-yellow-800' :
                        'bg-red-100 text-red-800'
                      }`}>
                        {slide.coverage_score.toFixed(0)}% coverage
                      </span>
                    </div>
                  </div>
                  {slide.feedback && slide.feedback.length > 0 && (
                    <div className="bg-gray-50 rounded-md p-3 mt-2">
                      <p className="text-sm font-medium text-gray-700 mb-1">Feedback:</p>
                      <ul className="space-y-1">
                        {slide.feedback.map((fb, idx) => (
                          <li key={idx} className="text-sm text-gray-600">• {fb}</li>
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