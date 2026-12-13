import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../components/Layout';
import { analysisAPI } from '../services/api';
import { Upload as UploadIcon, FileText, Music, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

const Upload: React.FC = () => {
  const [presentationName, setPresentationName] = useState('');
  const [pptFile, setPptFile] = useState<File | null>(null);
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const navigate = useNavigate();

  const handlePptChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.name.endsWith('.ppt') || file.name.endsWith('.pptx')) {
        setPptFile(file);
      } else {
        toast.error('Please select a valid PowerPoint file (.ppt or .pptx)');
      }
    }
  };

  const handleAudioChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.name.endsWith('.mp3') || file.name.endsWith('.wav') || file.name.endsWith('.m4a')) {
        setAudioFile(file);
      } else {
        toast.error('Please select a valid audio file (.mp3, .wav, or .m4a)');
      }
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!presentationName || !pptFile || !audioFile) {
      toast.error('Please fill in all fields');
      return;
    }

    setUploading(true);
    setUploadProgress(10);

    try {
      const response = await analysisAPI.upload(presentationName, pptFile, audioFile);
      setUploadProgress(100);
      toast.success('Analysis completed successfully!');
      setTimeout(() => {
        navigate(`/analysis/${response.data.id}`);
      }, 500);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  return (
    <Layout>
      <div className="max-w-3xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">New Presentation Analysis</h1>
          <p className="text-gray-600 mt-2">
            Upload your presentation and audio file for comprehensive AI-powered analysis
          </p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-8">
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Presentation Name */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Presentation Name *
              </label>
              <input
                type="text"
                value={presentationName}
                onChange={(e) => setPresentationName(e.target.value)}
                className="block w-full px-4 py-3 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                placeholder="e.g., Q4 Sales Review"
                required
              />
            </div>

            {/* PPT File Upload */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                PowerPoint File * (.ppt, .pptx)
              </label>
              <div className="mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-gray-300 border-dashed rounded-md hover:border-primary-400 transition">
                <div className="space-y-1 text-center">
                  <FileText className="mx-auto h-12 w-12 text-gray-400" />
                  <div className="flex text-sm text-gray-600">
                    <label className="relative cursor-pointer bg-white rounded-md font-medium text-primary-600 hover:text-primary-500">
                      <span>Upload a file</span>
                      <input
                        type="file"
                        className="sr-only"
                        accept=".ppt,.pptx"
                        onChange={handlePptChange}
                        required
                      />
                    </label>
                    <p className="pl-1">or drag and drop</p>
                  </div>
                  <p className="text-xs text-gray-500">PPT or PPTX up to 50MB</p>
                  {pptFile && (
                    <p className="text-sm text-green-600 font-medium mt-2">
                      ✓ {pptFile.name}
                    </p>
                  )}
                </div>
              </div>
            </div>

            {/* Audio File Upload */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Audio Recording * (.mp3, .wav, .m4a)
              </label>
              <div className="mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-gray-300 border-dashed rounded-md hover:border-primary-400 transition">
                <div className="space-y-1 text-center">
                  <Music className="mx-auto h-12 w-12 text-gray-400" />
                  <div className="flex text-sm text-gray-600">
                    <label className="relative cursor-pointer bg-white rounded-md font-medium text-primary-600 hover:text-primary-500">
                      <span>Upload a file</span>
                      <input
                        type="file"
                        className="sr-only"
                        accept=".mp3,.wav,.m4a"
                        onChange={handleAudioChange}
                        required
                      />
                    </label>
                    <p className="pl-1">or drag and drop</p>
                  </div>
                  <p className="text-xs text-gray-500">MP3, WAV, or M4A up to 100MB</p>
                  {audioFile && (
                    <p className="text-sm text-green-600 font-medium mt-2">
                      ✓ {audioFile.name}
                    </p>
                  )}
                </div>
              </div>
            </div>

            {/* Info Box */}
            <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
              <div className="flex">
                <AlertCircle className="h-5 w-5 text-blue-400 mt-0.5" />
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-blue-800">
                    Analysis Details
                  </h3>
                  <div className="mt-2 text-sm text-blue-700">
                    <p>Our AI will analyze:</p>
                    <ul className="list-disc list-inside mt-1 space-y-1">
                      <li>Pacing, pauses, and vocal variety</li>
                      <li>Content coverage and transitions</li>
                      <li>Slide quality and visual appeal</li>
                      <li>Slide-by-slide synchronization</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>

            {/* Upload Progress */}
            {uploading && (
              <div>
                <div className="flex justify-between text-sm text-gray-600 mb-2">
                  <span>Analyzing presentation...</span>
                  <span>{uploadProgress}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-primary-600 h-2 rounded-full transition-all duration-500"
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
                <p className="text-xs text-gray-500 mt-2">
                  This may take a few minutes depending on file size...
                </p>
              </div>
            )}

            {/* Submit Button */}
            <div className="flex justify-end space-x-4">
              <button
                type="button"
                onClick={() => navigate('/dashboard')}
                className="px-6 py-3 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 transition"
                disabled={uploading}
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={uploading || !presentationName || !pptFile || !audioFile}
                className="px-6 py-3 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed transition flex items-center space-x-2"
              >
                <UploadIcon className="w-4 h-4" />
                <span>{uploading ? 'Analyzing...' : 'Start Analysis'}</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </Layout>
  );
};

export default Upload;