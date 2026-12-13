import React, { useState } from 'react';
import { FileDown, Search, Copy, Check, FileText } from 'lucide-react';
import toast from 'react-hot-toast';

interface TranscriptViewerProps {
  transcript: string;
  presentationName: string;
  onDownload: () => void;
}

const TranscriptViewer: React.FC<TranscriptViewerProps> = ({ 
  transcript, 
  presentationName,
  onDownload 
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [copied, setCopied] = useState(false);

  const handleCopyTranscript = () => {
    navigator.clipboard.writeText(transcript);
    setCopied(true);
    toast.success('Transcript copied to clipboard');
    setTimeout(() => setCopied(false), 2000);
  };

  const highlightText = (text: string, highlight: string) => {
    if (!highlight.trim()) {
      return <span>{text}</span>;
    }
    
    const regex = new RegExp(`(${highlight.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
    const parts = text.split(regex);
    
    return (
      <span>
        {parts.map((part, i) => 
          regex.test(part) ? 
            <mark key={i} className="bg-yellow-200 px-1 rounded">{part}</mark> : 
            <span key={i}>{part}</span>
        )}
      </span>
    );
  };

  const paragraphs = transcript.split('\n').filter(p => p.trim());
  const wordCount = transcript.split(/\s+/).length;
  const charCount = transcript.length;

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-xl font-bold text-gray-900 flex items-center">
          <FileText className="w-6 h-6 mr-2 text-green-600" />
          Full Transcript
        </h3>
        <div className="flex space-x-2">
          <button
            onClick={handleCopyTranscript}
            className="flex items-center space-x-2 px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 transition text-sm"
          >
            {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
            <span>{copied ? 'Copied!' : 'Copy'}</span>
          </button>
          <button
            onClick={onDownload}
            className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 transition text-sm"
          >
            <FileDown className="w-4 h-4" />
            <span>Download PDF</span>
          </button>
        </div>
      </div>

      {/* Search Box */}
      <div className="mb-4">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search in transcript..."
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500 focus:border-transparent"
          />
        </div>
      </div>

      {/* Transcript Content */}
      <div className="bg-gray-50 rounded-lg p-6 max-h-96 overflow-y-auto border border-gray-200">
        <div className="space-y-4">
          {paragraphs.map((paragraph, idx) => (
            <p key={idx} className="text-gray-800 leading-relaxed">
              {highlightText(paragraph, searchTerm)}
            </p>
          ))}
        </div>
      </div>

      {/* Stats */}
      <div className="mt-4 flex justify-between items-center text-sm">
        <div className="flex space-x-6 text-gray-600">
          <div>
            <span className="font-medium">Words:</span> {wordCount.toLocaleString()}
          </div>
          <div>
            <span className="font-medium">Characters:</span> {charCount.toLocaleString()}
          </div>
        </div>
        <p className="text-gray-500 text-xs">
          💡 Download as PDF for easy sharing and printing
        </p>
      </div>
    </div>
  );
};

export default TranscriptViewer;