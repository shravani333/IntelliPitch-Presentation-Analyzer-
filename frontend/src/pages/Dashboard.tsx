import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Layout from '../components/Layout';
import { analysisAPI } from '../services/api';
import type { AnalysisSummary } from '../types';
import { format } from 'date-fns';
import { FileText, Archive, Trash2, Eye, Download, Plus } from 'lucide-react';
import toast from 'react-hot-toast';

const Dashboard: React.FC = () => {
  const [analyses, setAnalyses] = useState<AnalysisSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [showArchived, setShowArchived] = useState(false);

  useEffect(() => {
    fetchAnalyses();
  }, [showArchived]);

  const fetchAnalyses = async () => {
    try {
      const response = await analysisAPI.getHistory(0, 20, showArchived);
      setAnalyses(response.data);
    } catch (error) {
      toast.error('Failed to load analyses');
    } finally {
      setLoading(false);
    }
  };
  
  const handleDownloadTranscript = async (id: number, name: string) => {
    try {
      const response = await analysisAPI.downloadTranscript(id);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${name}_transcript.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Transcript downloaded');
    } catch (error) {
      toast.error('Failed to download transcript');
    }
  };
  
  const handleArchive = async (id: number) => {
    try {
      await analysisAPI.archive(id);
      toast.success('Analysis archived');
      fetchAnalyses();
    } catch (error) {
      toast.error('Failed to archive');
    }
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this analysis?')) {
      return;
    }

    try {
      await analysisAPI.delete(id);
      toast.success('Analysis deleted');
      fetchAnalyses();
    } catch (error) {
      toast.error('Failed to delete');
    }
  };

  const handleDownload = async (id: number, name: string) => {
    try {
      const response = await analysisAPI.downloadReport(id);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${name}_report.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Report downloaded');
    } catch (error) {
      toast.error('Failed to download report');
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 85) return 'text-green-600 bg-green-100';
    if (score >= 70) return 'text-blue-600 bg-blue-100';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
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

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Analysis History</h1>
            <p className="text-gray-600 mt-2">
              View and manage your presentation analyses
            </p>
          </div>
          <Link
            to="/upload"
            className="flex items-center space-x-2 px-6 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition"
          >
            <Plus className="w-5 h-5" />
            <span>New Analysis</span>
          </Link>
        </div>

        {/* Filter */}
        <div className="flex space-x-4">
          <button
            onClick={() => setShowArchived(false)}
            className={`px-4 py-2 rounded-md font-medium transition ${
              !showArchived
                ? 'bg-primary-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Active
          </button>
          <button
            onClick={() => setShowArchived(true)}
            className={`px-4 py-2 rounded-md font-medium transition ${
              showArchived
                ? 'bg-primary-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Archived
          </button>
        </div>

        {/* Analyses List */}
        {analyses.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              No analyses found
            </h3>
            <p className="text-gray-600 mb-6">
              {showArchived
                ? "You don't have any archived analyses"
                : "Get started by uploading your first presentation"}
            </p>
            {!showArchived && (
              <Link
                to="/upload"
                className="inline-flex items-center space-x-2 px-6 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition"
              >
                <Plus className="w-5 h-5" />
                <span>Create New Analysis</span>
              </Link>
            )}
          </div>
        ) : (
          <div className="grid gap-4">
            {analyses.map((analysis) => (
              <div
                key={analysis.id}
                className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition"
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <FileText className="w-6 h-6 text-primary-600" />
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900">
                          {analysis.presentation_name}
                        </h3>
                        <p className="text-sm text-gray-500">
                          {format(new Date(analysis.created_at), 'MMM dd, yyyy • h:mm a')}
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center space-x-4">
                    <div className="text-center">
                      <div
                        className={`text-2xl font-bold px-4 py-2 rounded-md ${getScoreColor(
                          analysis.overall_score
                        )}`}
                      >
                        {analysis.overall_score.toFixed(1)}
                      </div>
                      <p className="text-xs text-gray-500 mt-1">Overall Score</p>
                    </div>

                    <div className="flex space-x-2">
					  <Link
						to={`/analysis/${analysis.id}`}
						className="p-2 text-primary-600 hover:bg-primary-50 rounded-md transition"
						title="View Details"
					  >
						<Eye className="w-5 h-5" />
					  </Link>
					  <button
						onClick={() => handleDownload(analysis.id, analysis.presentation_name)}
						className="p-2 text-green-600 hover:bg-green-50 rounded-md transition"
						title="Download Report"
					  >
						<Download className="w-5 h-5" />
					  </button>
					  <button
						onClick={() => handleDownloadTranscript(analysis.id, analysis.presentation_name)}
						className="p-2 text-purple-600 hover:bg-purple-50 rounded-md transition"
						title="Download Transcript"
					  >
						<FileText className="w-5 h-5" />
					  </button>
					  {!analysis.is_archived && (
						<button
						  onClick={() => handleArchive(analysis.id)}
						  className="p-2 text-yellow-600 hover:bg-yellow-50 rounded-md transition"
						  title="Archive"
						>
						  <Archive className="w-5 h-5" />
						</button>
					  )}
					  <button
						onClick={() => handleDelete(analysis.id)}
						className="p-2 text-red-600 hover:bg-red-50 rounded-md transition"
						title="Delete"
					  >
						<Trash2 className="w-5 h-5" />
					  </button>
					</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
};

export default Dashboard;