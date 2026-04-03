'use client';

import { CheckCircle2, XCircle, AlertTriangle, HelpCircle, ExternalLink } from 'lucide-react';

export type ClaimStatus = 'SUPPORTED' | 'UNSUPPORTED' | 'CONFLICTING' | 'UNCERTAIN';

interface ClaimProps {
  text: string;
  status: ClaimStatus;
  sources?: string[];
  evidence?: string;
}

const STATUS_CONFIG = {
  SUPPORTED: {
    icon: <CheckCircle2 className="w-5 h-5" />,
    color: 'bg-green-50 border-green-200 text-green-700',
    iconColor: 'text-green-500',
    label: 'Supported',
  },
  UNSUPPORTED: {
    icon: <XCircle className="w-5 h-5" />,
    color: 'bg-red-50 border-red-200 text-red-700',
    iconColor: 'text-red-500',
    label: 'Unsupported',
  },
  CONFLICTING: {
    icon: <AlertTriangle className="w-5 h-5" />,
    color: 'bg-orange-50 border-orange-200 text-orange-700',
    iconColor: 'text-orange-500',
    label: 'Conflicting',
  },
  UNCERTAIN: {
    icon: <HelpCircle className="w-5 h-5" />,
    color: 'bg-gray-50 border-gray-200 text-gray-700',
    iconColor: 'text-gray-400',
    label: 'Uncertain',
  },
};

export default function ClaimAnalysis({ text, status, sources, evidence }: ClaimProps) {
  const config = STATUS_CONFIG[status];

  return (
    <div className={`rounded-xl border-2 ${config.color} p-4 transition-all hover:scale-[1.01]`}>
      <div className="flex justify-between items-start gap-3">
        <div className="flex-1">
          <p className="font-medium text-gray-900 leading-snug">{text}</p>
        </div>
        <div className={`flex items-center gap-1.5 px-2 py-1 rounded-full bg-white/50 text-[10px] font-bold uppercase tracking-wider border border-white/20 shadow-sm ${config.iconColor}`}>
          {config.icon}
          {config.label}
        </div>
      </div>

      {(evidence || (sources && sources.length > 0)) && (
        <div className="mt-4 space-y-3 pt-3 border-t border-black/5">
          {evidence && (
            <p className="text-sm text-gray-700 leading-relaxed italic border-l-2 border-current/20 pl-3">
              "{evidence}"
            </p>
          )}
          
          {sources && sources.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {sources.map((source, idx) => (
                <div 
                  key={idx}
                  className="flex items-center gap-1.5 px-2 py-1 rounded-md bg-white/40 border border-white/20 text-[10px] font-mono text-gray-600 hover:bg-white/60 transition-colors cursor-default"
                >
                  <ExternalLink className="w-3 h-3" />
                  {source}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
