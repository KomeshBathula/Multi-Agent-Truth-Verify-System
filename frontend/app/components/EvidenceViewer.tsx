'use client';

import { EvidenceSummary } from '@/app/types';
import { 
  CheckCircle2, XCircle, AlertTriangle, HelpCircle, 
  Database, BookOpen, PieChart, ExternalLink 
} from 'lucide-react';
import { PieChart as RechartsPie, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';

interface EvidenceViewerProps {
  summary: EvidenceSummary;
  sources: string[];
}

export default function EvidenceViewer({ summary, sources }: EvidenceViewerProps) {
  const pieData = [
    { name: 'Supported', value: summary.supported_claims.length, color: '#22C55E' },
    { name: 'Unsupported', value: summary.unsupported_claims.length, color: '#EF4444' },
    { name: 'Conflicting', value: summary.conflicting_claims.length, color: '#F97316' },
    { name: 'Insufficient', value: summary.insufficient_claims.length, color: '#94A3B8' },
  ].filter(item => item.value > 0);

  return (
    <div className="bg-white rounded-2xl border-2 border-gray-100 overflow-hidden shadow-sm">
      {/* Header */}
      <div className="px-6 py-4 bg-gradient-to-r from-green-50 to-emerald-50 border-b border-green-100">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-green-100 rounded-xl">
              <Database className="w-5 h-5 text-green-600" />
            </div>
            <div>
              <h3 className="font-black text-gray-900 uppercase tracking-tight">Evidence Summary</h3>
              <p className="text-xs text-gray-500">Claim verification breakdown</p>
            </div>
          </div>
          <div className="text-right">
            <div className="text-3xl font-black text-green-600">{Math.round(summary.support_ratio * 100)}%</div>
            <div className="text-[10px] font-bold uppercase tracking-widest text-gray-400">Support Ratio</div>
          </div>
        </div>
      </div>

      <div className="p-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Pie Chart */}
        <div className="h-48 flex items-center justify-center">
          <ResponsiveContainer width="100%" height="100%">
            <RechartsPie>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={70}
                paddingAngle={3}
                dataKey="value"
              >
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                formatter={(value, name) => [`${value} claims`, name]}
                contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
              />
            </RechartsPie>
          </ResponsiveContainer>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 gap-3">
          <div className="p-3 bg-green-50 rounded-xl border border-green-100">
            <div className="flex items-center gap-2 text-green-600 mb-1">
              <CheckCircle2 className="w-4 h-4" />
              <span className="text-[10px] font-bold uppercase tracking-widest">Supported</span>
            </div>
            <div className="text-2xl font-black text-green-700">{summary.supported_claims.length}</div>
          </div>

          <div className="p-3 bg-red-50 rounded-xl border border-red-100">
            <div className="flex items-center gap-2 text-red-600 mb-1">
              <XCircle className="w-4 h-4" />
              <span className="text-[10px] font-bold uppercase tracking-widest">Unsupported</span>
            </div>
            <div className="text-2xl font-black text-red-700">{summary.unsupported_claims.length}</div>
          </div>

          <div className="p-3 bg-orange-50 rounded-xl border border-orange-100">
            <div className="flex items-center gap-2 text-orange-600 mb-1">
              <AlertTriangle className="w-4 h-4" />
              <span className="text-[10px] font-bold uppercase tracking-widest">Conflicting</span>
            </div>
            <div className="text-2xl font-black text-orange-700">{summary.conflicting_claims.length}</div>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
            <div className="flex items-center gap-2 text-slate-600 mb-1">
              <HelpCircle className="w-4 h-4" />
              <span className="text-[10px] font-bold uppercase tracking-widest">Insufficient</span>
            </div>
            <div className="text-2xl font-black text-slate-700">{summary.insufficient_claims.length}</div>
          </div>
        </div>
      </div>

      {/* Knowledge Gaps */}
      {summary.knowledge_gaps && (
        <div className="px-6 pb-4">
          <div className="p-4 bg-amber-50 rounded-xl border border-amber-200">
            <div className="flex items-start gap-3">
              <BookOpen className="w-5 h-5 text-amber-600 mt-0.5" />
              <div>
                <h4 className="font-bold text-amber-800 text-sm">Knowledge Gaps Detected</h4>
                <p className="text-xs text-amber-700 mt-1">{summary.knowledge_gaps}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Sources List */}
      {sources.length > 0 && (
        <div className="px-6 pb-6">
          <div className="flex items-center gap-2 mb-3">
            <PieChart className="w-4 h-4 text-gray-400" />
            <span className="text-[10px] font-bold uppercase tracking-widest text-gray-500">
              {sources.length} Sources Retrieved
            </span>
          </div>
          <div className="flex flex-wrap gap-2">
            {sources.map((source, idx) => (
              <div 
                key={idx}
                className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-50 rounded-lg border border-gray-100 text-xs font-medium text-gray-600 hover:bg-gray-100 transition-colors cursor-default"
              >
                <ExternalLink className="w-3 h-3" />
                <span className="truncate max-w-[200px]">{source}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Claim Lists (Collapsible) */}
      <div className="border-t border-gray-100">
        {summary.supported_claims.length > 0 && (
          <details className="group">
            <summary className="px-6 py-3 bg-green-50/50 cursor-pointer flex items-center gap-2 text-sm font-bold text-green-700 hover:bg-green-50 transition-colors">
              <CheckCircle2 className="w-4 h-4" />
              View Supported Claims ({summary.supported_claims.length})
            </summary>
            <div className="px-6 py-3 space-y-2 bg-green-50/30">
              {summary.supported_claims.map((claim, idx) => (
                <p key={idx} className="text-sm text-gray-700 pl-6 border-l-2 border-green-300">
                  {claim}
                </p>
              ))}
            </div>
          </details>
        )}

        {summary.unsupported_claims.length > 0 && (
          <details className="group">
            <summary className="px-6 py-3 bg-red-50/50 cursor-pointer flex items-center gap-2 text-sm font-bold text-red-700 hover:bg-red-50 transition-colors">
              <XCircle className="w-4 h-4" />
              View Unsupported Claims ({summary.unsupported_claims.length})
            </summary>
            <div className="px-6 py-3 space-y-2 bg-red-50/30">
              {summary.unsupported_claims.map((claim, idx) => (
                <p key={idx} className="text-sm text-gray-700 pl-6 border-l-2 border-red-300">
                  {claim}
                </p>
              ))}
            </div>
          </details>
        )}

        {summary.conflicting_claims.length > 0 && (
          <details className="group">
            <summary className="px-6 py-3 bg-orange-50/50 cursor-pointer flex items-center gap-2 text-sm font-bold text-orange-700 hover:bg-orange-50 transition-colors">
              <AlertTriangle className="w-4 h-4" />
              View Conflicting Claims ({summary.conflicting_claims.length})
            </summary>
            <div className="px-6 py-3 space-y-2 bg-orange-50/30">
              {summary.conflicting_claims.map((claim, idx) => (
                <p key={idx} className="text-sm text-gray-700 pl-6 border-l-2 border-orange-300">
                  {claim}
                </p>
              ))}
            </div>
          </details>
        )}
      </div>
    </div>
  );
}
