import React from 'react';

interface ScoreCardProps {
  title: string;
  score: number;
  icon?: React.ReactNode;
  description?: string;
}

const ScoreCard: React.FC<ScoreCardProps> = ({ title, score, icon, description }) => {
  const getScoreColor = (score: number) => {
    if (score >= 85) return 'text-green-600';
    if (score >= 70) return 'text-blue-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBackground = (score: number) => {
    if (score >= 85) return 'bg-green-50 border-green-200';
    if (score >= 70) return 'bg-blue-50 border-blue-200';
    if (score >= 60) return 'bg-yellow-50 border-yellow-200';
    return 'bg-red-50 border-red-200';
  };

  const getGrade = (score: number) => {
    if (score >= 90) return 'A+';
    if (score >= 85) return 'A';
    if (score >= 80) return 'A-';
    if (score >= 75) return 'B+';
    if (score >= 70) return 'B';
    if (score >= 65) return 'B-';
    if (score >= 60) return 'C+';
    return 'C';
  };

  return (
    <div className={`p-6 rounded-lg border-2 ${getScoreBackground(score)} transition-all hover:shadow-md`}>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          {icon && <div className="text-gray-600">{icon}</div>}
          <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
            {title}
          </h3>
        </div>
        <div className={`text-2xl font-bold ${getScoreColor(score)}`}>
          {getGrade(score)}
        </div>
      </div>
      
      <div className="space-y-2">
        <div className="flex items-end space-x-2">
          <span className={`text-4xl font-bold ${getScoreColor(score)}`}>
            {score.toFixed(1)}
          </span>
          <span className="text-gray-500 text-lg mb-1">/100</span>
        </div>
        
        {/* Progress Bar */}
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className={`h-2 rounded-full transition-all ${
              score >= 85 ? 'bg-green-500' :
              score >= 70 ? 'bg-blue-500' :
              score >= 60 ? 'bg-yellow-500' : 'bg-red-500'
            }`}
            style={{ width: `${score}%` }}
          />
        </div>
        
        {description && (
          <p className="text-xs text-gray-600 mt-2">{description}</p>
        )}
      </div>
    </div>
  );
};

export default ScoreCard;