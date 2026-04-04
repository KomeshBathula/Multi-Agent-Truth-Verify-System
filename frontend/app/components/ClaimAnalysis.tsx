'use client';

import { CheckCircle2, XCircle, AlertTriangle, HelpCircle, ExternalLink, CircleDashed, CircleCheck } from 'lucide-react';

export type ClaimStatus = 'SUPPORTED' | 'UNSUPPORTED' | 'CONFLICTING' | 'INSUFFICIENT' | 'PARTIALLY_SUPPORTED' | 'UNCERTAIN';

interface ClaimProps {
  text: string;
  status: ClaimStatus;
  importance?: 'critical' | 'major' | 'minor';
  sources?: string[];
  evidence?: string;
  confidence?: number;
}

const STATUS_CONFIG = {
  SUPPORTED: {
    icon: <CheckCircle2 className="w-5 h-5" />,
    color: 'bg-green-50 border-green-200 text-green-700',
    iconColor: 'text-green-500',
    label: 'Supported',
    description: 'Evidence supports this claim',
  },
  PARTIALLY_SUPPORTED: {
    icon: <CircleCheck className="w-5 h-5" />,
    color: 'bg-teal-50 border-teal-200 text-teal-700',
    iconColor: 'text-teal-500',
    label: 'Partial',
    description: 'Some evidence, not conclusive',
  },
  UNSUPPORTED: {
    icon: <XCircle className="w-5 h-5" />,
    color: 'bg-red-50 border-red-200 text-red-700',
    iconColor: 'text-red-500',
    label: 'Unsupported',
    description: 'No supporting evidence found',
  },
  CONFLICTING: {
    icon: <AlertTriangle className="w-5 h-5" />,
    color: 'bg-orange-50 border-orange-200 text-orange-700',
    iconColor: 'text-orange-500',
    label: 'Conflicting',
    description: 'Evidence contradicts this claim',
  },
  INSUFFICIENT: {
    icon: <CircleDashed className="w-5 h-5" />,
    color: 'bg-slate-50 border-slate-200 text-slate-700',
    iconColor: 'text-slate-400',
    label: 'Insufficient',
    description: 'Not enough evidence to verify',
  },
  UNCERTAIN: {
    icon: <HelpCircle className="w-5 h-5" />,
    color: 'bg-gray-50 border-gray-200 text-gray-700',
    iconColor: 'text-gray-400',
    label: 'Uncertain',
    description: 'Unable to determine status',
  },
};

const IMPORTANCE_CONFIG = {
  critical: {
    badge: 'bg-red-100 text-red-700 border-red-200',
    label: 'Critical',
  },
  major: {
    badge: 'bg-orange-100 text-orange-700 border-orange-200',
    label: 'Major',
  },
  minor: {
    badge: 'bg-gray-100 text-gray-600 border-gray-200',
    label: 'Minor',
  },
};

export default function ClaimAnalysis({ text, status, importance, sources, evidence, confidence }: ClaimProps) {
  // Handle unknown status gracefully
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.UNCERTAIN;
  const importanceConfig = importance ? IMPORTANCE_CONFIG[importance] : null;

  return (
    <div className={`rounded-xl border-2 ${config.color} p-4 transition-all hover:scale-[1.01] hover:shadow-md`}>
      {/* Header with status and importance */}
      <div className="flex justify-between items-start gap-3 mb-2">
        <div className="flex-1">
          <p className="font-medium text-gray-900 leading-snug">{text}</p>
        </div>
        <div className="flex flex-col items-end gap-1.5">
          <div className={`flex items-center gap-1.5 px-2 py-1 rounded-full bg-white/50 text-[10px] font-bold uppercase tracking-wider border border-white/20 shadow-sm ${config.iconColor}`}>
            {config.icon}
            {config.label}
          </div>
          {importanceConfig && (
            <span className={`px-2 py-0.5 rounded-full text-[9px] font-bold uppercase tracking-wider border ${importanceConfig.badge}`}>
              {importanceConfig.label}
            </span>
          )}
        </div>
      </div>

      {/* Confidence bar */}
      {confidence !== undefined && (
        <div className="mt-3 mb-2">
          <div className="flex justify-between items-center mb-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-gray-500">Confidence</span>
            <span className="text-[10px] font-bold text-gray-700">{Math.round(confidence * 100)}%</span>
          </div>
          <div className="w-full h-1.5 bg-gray-200 rounded-full overflow-hidden">
            <div 
              className={`h-full transition-all duration-500 ${
                confidence >= 0.7 ? 'bg-green-500' : 
                confidence >= 0.4 ? 'bg-yellow-500' : 'bg-red-500'
              }`}
              style={{ width: `${confidence * 100}%` }}
            />
          </div>
        </div>
      )}

      {/* Evidence and sources */}
      {(evidence || (sources && sources.length > 0)) && (
        <div className="mt-4 space-y-3 pt-3 border-t border-black/5">
          {evidence && (
            <div className="space-y-1">
              <span className="text-[9px] font-bold uppercase tracking-wider text-gray-500">Evidence</span>
              <p className="text-sm text-gray-700 leading-relaxed italic border-l-2 border-current/20 pl-3 bg-white/30 py-1">
                &ldquo;{evidence}&rdquo;
              </p>
            </div>
          )}
          
          {sources && sources.length > 0 && (
            <div className="space-y-1">
              <span className="text-[9px] font-bold uppercase tracking-wider text-gray-500">Sources</span>
              <div className="flex flex-wrap gap-2">
                {sources.map((source, idx) => (
                  <div 
                    key={idx}
                    className="flex items-center gap-1.5 px-2 py-1 rounded-md bg-white/40 border border-white/20 text-[10px] font-mono text-gray-600 hover:bg-white/60 transition-colors cursor-default"
                  >
                    <ExternalLink className="w-3 h-3" />
                    <span className="truncate max-w-[150px]">{source}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Status description tooltip */}
      <div className="mt-2 text-[10px] text-gray-500 italic">
        {config.description}
      </div>
    </div>
  );
}
