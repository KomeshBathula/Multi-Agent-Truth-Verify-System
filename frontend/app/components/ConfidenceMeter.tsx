'use client';

import { 
  Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer 
} from 'recharts';
import { ConfidenceLevel, ConfidenceBreakdown } from '@/app/types';
import { Target, TrendingDown, TrendingUp, AlertCircle, Database } from 'lucide-react';

interface ConfidenceMeterProps {
  score: number;
  level: ConfidenceLevel;
  reason: string;
  breakdown: ConfidenceBreakdown;
}

export default function ConfidenceMeter({ score, level, reason, breakdown }: ConfidenceMeterProps) {
  // Prep data for Radar chart
  const radarData = [
    { factor: 'Evidence', value: (breakdown.claim_evidence || breakdown.evidence_contribution || 0) * 100, full: 100 },
    { factor: 'Critique', value: (1 + (breakdown.critic_penalty || 0)) * 100, full: 100 },
    { factor: 'Improvement', value: (breakdown.round_improvement || 0) * 100, full: 100 },
    { factor: 'Clarity', value: score * 100, full: 100 },
    { factor: 'Safety', value: 95, full: 100 }, // Simulated for now
  ];

  const getColor = (lvl: string) => {
    switch (lvl) {
      case 'high': return 'text-green-600 border-green-200 bg-green-50 shadow-green-100';
      case 'moderate': return 'text-orange-600 border-orange-200 bg-orange-50 shadow-orange-100';
      case 'low': return 'text-red-600 border-red-200 bg-red-50 shadow-red-100';
      default: return 'text-gray-600 border-gray-200 bg-gray-50';
    }
  };

  const getProgressColor = (lvl: string) => {
    switch (lvl) {
      case 'high': return 'bg-green-500 shadow-[0_0_12px_rgba(34,197,94,0.4)]';
      case 'moderate': return 'bg-orange-500 shadow-[0_0_12px_rgba(249,115,22,0.4)]';
      case 'low': return 'bg-red-500 shadow-[0_0_12px_rgba(239,68,68,0.4)]';
      default: return 'bg-gray-500';
    }
  };

  return (
    <div className="bg-white rounded-2xl border-2 border-gray-100 p-6 shadow-sm hover:shadow-md transition-all">
      <div className="flex flex-col md:flex-row items-center gap-8">
        {/* Gauge Section */}
        <div className="flex flex-col items-center gap-4 min-w-[200px]">
          <div className="relative w-40 h-40 flex items-center justify-center">
            {/* SVG Ring Gauge */}
            <svg className="w-full h-full -rotate-90">
              <circle 
                cx="80" cy="80" r="70" 
                fill="none" 
                stroke="#F3F4F6" 
                strokeWidth="12"
              />
              <circle 
                cx="80" cy="80" r="70" 
                fill="none" 
                stroke="currentColor" 
                strokeWidth="12" 
                strokeDasharray={440}
                strokeDashoffset={440 - (440 * score)}
                className={`${getProgressColor(level).split(' ')[0]} transition-all duration-1000 ease-out`}
                strokeLinecap="round"
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
              <span className={`text-4xl font-black ${getColor(level).split(' ')[0]}`}>
                {Math.round(score * 100)}%
              </span>
              <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded-full border ${getColor(level)} mt-1`}>
                {level}
              </span>
            </div>
          </div>
          <div className="text-center space-y-1">
            <h4 className="font-bold text-gray-900">Truth Probability</h4>
            <p className="text-xs text-gray-500 max-w-[200px] leading-relaxed italic">
              {reason}
            </p>
          </div>
        </div>

        {/* Breakdown Section */}
        <div className="flex-1 w-full space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="p-3 bg-gray-50 rounded-xl border border-gray-100 space-y-2">
              <div className="flex items-center gap-2 text-gray-600">
                <Target className="w-4 h-4 text-blue-500" />
                <span className="text-xs font-bold uppercase tracking-wider">Evidence Grounding</span>
              </div>
              <div className="flex items-end justify-between">
                <span className="text-2xl font-black text-gray-900">+{Math.round((breakdown.claim_evidence || breakdown.evidence_contribution || 0) * 100)}%</span>
                <span className="text-[10px] text-gray-400 mb-1">Impact score</span>
              </div>
            </div>

            <div className="p-3 bg-gray-50 rounded-xl border border-gray-100 space-y-2">
              <div className="flex items-center gap-2 text-gray-600">
                <TrendingDown className="w-4 h-4 text-red-500" />
                <span className="text-xs font-bold uppercase tracking-wider">Critic Scrutiny</span>
              </div>
              <div className="flex items-end justify-between">
                <span className="text-2xl font-black text-gray-900">{Math.round((breakdown.critic_penalty || 0) * 100)}%</span>
                <span className="text-[10px] text-gray-400 mb-1">Penalty applied</span>
              </div>
            </div>

            {breakdown.round_improvement !== undefined && (
              <div className="p-3 bg-gray-50 rounded-xl border border-gray-100 space-y-2">
                <div className="flex items-center gap-2 text-gray-600">
                  <TrendingUp className="w-4 h-4 text-green-500" />
                  <span className="text-xs font-bold uppercase tracking-wider">Round Improvement</span>
                </div>
                <div className="flex items-end justify-between">
                  <span className="text-2xl font-black text-gray-900">+{Math.round((breakdown.round_improvement || 0) * 100)}%</span>
                  <span className="text-[10px] text-gray-400 mb-1">Refinement bonus</span>
                </div>
              </div>
            )}

            {breakdown.retrieval_bonus !== undefined && breakdown.retrieval_bonus > 0 && (
              <div className="p-3 bg-gray-50 rounded-xl border border-gray-100 space-y-2">
                <div className="flex items-center gap-2 text-gray-600">
                  <Database className="w-4 h-4 text-purple-500" />
                  <span className="text-xs font-bold uppercase tracking-wider">Retrieval Context</span>
                </div>
                <div className="flex items-end justify-between">
                  <span className="text-2xl font-black text-gray-900">+{Math.round((breakdown.retrieval_bonus || 0) * 100)}%</span>
                  <span className="text-[10px] text-gray-400 mb-1">Retrieval bonus</span>
                </div>
              </div>
            )}

            {breakdown.confidence_cap_applied && (
              <div className="p-3 bg-red-50 rounded-xl border border-red-100 space-y-2 sm:col-span-2">
                <div className="flex items-center gap-2 text-red-600">
                  <AlertCircle className="w-4 h-4" />
                  <span className="text-xs font-bold uppercase tracking-wider">Safety Cap Active</span>
                </div>
                <p className="text-xs font-medium text-red-800 italic">
                  "{breakdown.confidence_cap_applied}"
                </p>
              </div>
            )}
          </div>
          
          {/* Radar Visualization */}
          <div className="h-48 w-full hidden lg:block">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart cx="50%" cy="50%" outerRadius="80%" data={radarData}>
                <PolarGrid stroke="#E5E7EB" />
                <PolarAngleAxis dataKey="factor" tick={{ fill: '#6B7280', fontSize: 10, fontWeight: 700 }} />
                <Radar
                  name="Confidence"
                  dataKey="value"
                  stroke="#8B5CF6"
                  fill="#8B5CF6"
                  fillOpacity={0.2}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
