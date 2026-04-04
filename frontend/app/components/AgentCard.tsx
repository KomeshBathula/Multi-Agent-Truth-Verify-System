'use client';

import { ReactNode } from 'react';
import { User, ShieldAlert, Database, Scale } from 'lucide-react';

type AgentType = 'generator' | 'critic' | 'evidence' | 'judge' | 'claim';

interface AgentCardProps {
  type: AgentType;
  title: string;
  content: string;
  reasoning?: string;
  metadata?: Record<string, unknown>;
  children?: ReactNode;
}

const AGENT_CONFIG = {
  generator: {
    icon: <User className="w-5 h-5" />,
    color: 'bg-blue-50 border-blue-200',
    headerColor: 'text-blue-700',
    iconBg: 'bg-blue-100',
  },
  critic: {
    icon: <ShieldAlert className="w-5 h-5" />,
    color: 'bg-red-50 border-red-200',
    headerColor: 'text-red-700',
    iconBg: 'bg-red-100',
  },
  evidence: {
    icon: <Database className="w-5 h-5" />,
    color: 'bg-green-50 border-green-200',
    headerColor: 'text-green-700',
    iconBg: 'bg-green-100',
  },
  judge: {
    icon: <Scale className="w-5 h-5" />,
    color: 'bg-yellow-50 border-yellow-200',
    headerColor: 'text-yellow-700',
    iconBg: 'bg-yellow-100',
  },
  claim: {
    icon: <Database className="w-5 h-5" />,
    color: 'bg-purple-50 border-purple-200',
    headerColor: 'text-purple-700',
    iconBg: 'bg-purple-100',
  },
};

export default function AgentCard({ type, title, content, reasoning, children }: AgentCardProps) {
  const config = AGENT_CONFIG[type];

  return (
    <div className={`rounded-xl border-2 ${config.color} p-4 transition-all hover:shadow-md`}>
      <div className="flex items-center gap-2 mb-3">
        <div className={`p-2 rounded-lg ${config.iconBg} ${config.headerColor}`}>
          {config.icon}
        </div>
        <h3 className={`font-bold uppercase tracking-wider text-sm ${config.headerColor}`}>
          {title}
        </h3>
      </div>
      
      <div className="space-y-3">
        <div className="text-gray-800 text-sm whitespace-pre-wrap leading-relaxed bg-white/50 p-3 rounded-lg border border-white/20">
          {content}
        </div>
        
        {reasoning && (
          <div className="text-xs text-gray-500 italic bg-black/5 p-2 rounded-md">
            <strong>Reasoning:</strong> {reasoning}
          </div>
        )}
        
        {children && <div className="mt-4 pt-4 border-t border-gray-100">{children}</div>}
      </div>
    </div>
  );
}
