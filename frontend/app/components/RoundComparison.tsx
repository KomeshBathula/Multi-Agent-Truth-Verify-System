'use client';

import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell 
} from 'recharts';
import { ImprovementSummary } from '@/app/types';
import { TrendingUp, Sparkles, Activity, ShieldCheck } from 'lucide-react';

interface RoundComparisonProps {
  summary: ImprovementSummary;
}

export default function RoundComparison({ summary }: RoundComparisonProps) {
  const chartData = [
    { name: 'Flaws', R1: summary.flaws_resolved + summary.flaws_unresolved, R2: summary.flaws_unresolved + summary.new_flaws_found },
    { name: 'Unsup. Claims', R1: summary.r1_unsupported_claims, R2: summary.r2_unsupported_claims },
  ];

  const levelColors = {
    SIGNIFICANT: 'bg-green-100 text-green-700 border-green-200',
    SOME: 'bg-blue-100 text-blue-700 border-blue-200',
    NONE: 'bg-gray-100 text-gray-700 border-gray-200',
    REGRESSION: 'bg-red-100 text-red-700 border-red-200',
    UNKNOWN: 'bg-gray-100 text-gray-700 border-gray-200',
  };

  return (
    <div className="bg-white rounded-2xl border-2 border-gray-100 p-6 shadow-sm overflow-hidden">
      <div className="flex flex-col sm:flex-row justify-between items-start gap-4 mb-8">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <h3 className="text-xl font-black text-gray-900 uppercase tracking-tight">Iterative Improvement</h3>
            <div className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-widest border ${levelColors[summary.improvement_level]}`}>
              {summary.improvement_level} Improvement
            </div>
          </div>
          <p className="text-xs text-gray-500 font-medium">Measuring reasoning refinement across multi-round debate</p>
        </div>
        
        <div className="flex flex-col items-center justify-center p-3 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-2xl text-white shadow-lg shadow-purple-100">
          <span className="text-3xl font-black">{Math.round(summary.real_improvement_score * 100)}%</span>
          <span className="text-[10px] font-bold uppercase tracking-widest opacity-80">Refinement Score</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
        {/* Metric Cards */}
        <div className="grid grid-cols-2 gap-4">
          <div className="p-4 bg-gray-50 rounded-2xl border border-gray-100 space-y-2 group hover:border-indigo-200 transition-all">
            <div className="flex items-center gap-2 text-indigo-500">
              <ShieldCheck className="w-4 h-4" />
              <span className="text-[10px] font-bold uppercase tracking-widest text-gray-400">Flaw Reduction</span>
            </div>
            <div className="flex items-end justify-between">
              <span className="text-2xl font-black text-gray-900">
                {summary.flaws_resolved > 0 ? `-${Math.round((summary.flaws_resolved / (summary.flaws_resolved + summary.flaws_unresolved)) * 100)}%` : '0%'}
              </span>
              <TrendingUp className="w-5 h-5 text-green-500 mb-1 group-hover:translate-y-[-2px] transition-transform" />
            </div>
          </div>

          <div className="p-4 bg-gray-50 rounded-2xl border border-gray-100 space-y-2 group hover:border-indigo-200 transition-all">
            <div className="flex items-center gap-2 text-blue-500">
              <Activity className="w-4 h-4" />
              <span className="text-[10px] font-bold uppercase tracking-widest text-gray-400">Support Ratio ↑</span>
            </div>
            <div className="flex items-end justify-between">
              <span className="text-2xl font-black text-gray-900">+{Math.round(summary.support_improvement * 100)}%</span>
              <Sparkles className="w-5 h-5 text-yellow-500 mb-1 group-hover:scale-110 transition-transform" />
            </div>
          </div>

          <div className="p-4 bg-gray-50 rounded-2xl border border-gray-100 space-y-2 lg:col-span-2">
            <div className="flex items-center gap-2 text-gray-400">
              <div className="w-2 h-2 rounded-full bg-blue-500" />
              <span className="text-[10px] font-bold uppercase tracking-widest">Evidence Consistency Score</span>
            </div>
            <div className="w-full h-2 bg-gray-200 rounded-full mt-2 overflow-hidden">
              <div 
                className="h-full bg-blue-500 transition-all duration-1000" 
                style={{ width: `${summary.evidence_consistency_score * 100}%` }}
              />
            </div>
            <p className="text-[10px] text-gray-500 italic mt-1 font-medium">
              Score: {summary.evidence_consistency_score.toFixed(2)} / 1.00
            </p>
          </div>
        </div>

        {/* Visual Bar Chart */}
        <div className="h-64 w-full bg-gray-50/50 rounded-2xl border border-dashed border-gray-200 p-4">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
              <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 700, fill: '#9CA3AF' }} />
              <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 700, fill: '#9CA3AF' }} />
              <Tooltip 
                cursor={{ fill: '#F3F4F6' }}
                contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgba(0,0,0,0.1)' }}
              />
              <Bar dataKey="R1" fill="#94A3B8" radius={[4, 4, 0, 0]} barSize={32} />
              <Bar dataKey="R2" fill="#8B5CF6" radius={[4, 4, 0, 0]} barSize={32} />
            </BarChart>
          </ResponsiveContainer>
          <div className="flex justify-center gap-4 mt-2">
            <div className="flex items-center gap-1.5">
              <div className="w-3 h-3 bg-slate-400 rounded-sm" />
              <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">Round 1</span>
            </div>
            <div className="flex items-center gap-1.5">
              <div className="w-3 h-3 bg-purple-500 rounded-sm" />
              <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">Round 2</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
