'use client';

import { useState, useEffect, useMemo } from 'react';
import { User, ShieldAlert, Database, Scale, CheckCircle2, Loader2 } from 'lucide-react';

const LOADING_STAGES = [
  { id: 'gen1', label: 'Generating response', icon: User, color: 'text-blue-500', duration: 5 },
  { id: 'crit1', label: 'Analyzing for flaws', icon: ShieldAlert, color: 'text-red-500', duration: 5 },
  { id: 'evid1', label: 'Checking evidence', icon: Database, color: 'text-emerald-500', duration: 4 },
  { id: 'gen2', label: 'Refining response', icon: User, color: 'text-blue-500', duration: 5 },
  { id: 'crit2', label: 'Re-evaluating', icon: ShieldAlert, color: 'text-red-500', duration: 4 },
  { id: 'evid2', label: 'Final evidence check', icon: Database, color: 'text-emerald-500', duration: 3 },
  { id: 'judge', label: 'Synthesizing answer', icon: Scale, color: 'text-amber-500', duration: 3 },
];

const STAGE_THRESHOLDS = LOADING_STAGES.reduce<number[]>((acc, stage, idx) => {
  const prev = idx === 0 ? 0 : acc[idx - 1];
  acc.push(prev + stage.duration);
  return acc;
}, []);

export default function LoadingState() {
  const [elapsedTime, setElapsedTime] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setElapsedTime(prev => prev + 1), 1000);
    return () => clearInterval(timer);
  }, []);

  const currentStageIndex = useMemo(() => {
    for (let i = 0; i < STAGE_THRESHOLDS.length; i++) {
      if (elapsedTime < STAGE_THRESHOLDS[i]) return i;
    }
    return LOADING_STAGES.length - 1;
  }, [elapsedTime]);

  return (
    <div className="max-w-xl mx-auto px-4 py-12">
      <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
        {/* Header */}
        <div className="flex items-center gap-4 mb-6">
          <div className="w-12 h-12 rounded-xl bg-indigo-100 flex items-center justify-center">
            <Loader2 className="w-6 h-6 text-indigo-600 animate-spin" />
          </div>
          <div>
            <h3 className="font-semibold text-gray-900">Analyzing your query...</h3>
            <p className="text-sm text-gray-500">{elapsedTime}s elapsed</p>
          </div>
        </div>

        {/* Stages */}
        <div className="space-y-2">
          {LOADING_STAGES.map((stage, idx) => {
            const isComplete = idx < currentStageIndex;
            const isCurrent = idx === currentStageIndex;
            const Icon = stage.icon;

            return (
              <div 
                key={stage.id}
                className={`flex items-center gap-3 p-2.5 rounded-lg transition-all ${
                  isCurrent ? 'bg-indigo-50 border border-indigo-200' :
                  isComplete ? 'bg-gray-50' : 'opacity-40'
                }`}
              >
                <div className={`w-7 h-7 rounded-full flex items-center justify-center ${
                  isComplete ? 'bg-emerald-100' :
                  isCurrent ? 'bg-indigo-100' : 'bg-gray-100'
                }`}>
                  {isComplete ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  ) : isCurrent ? (
                    <Loader2 className={`w-4 h-4 ${stage.color} animate-spin`} />
                  ) : (
                    <div className="w-2 h-2 rounded-full bg-gray-300" />
                  )}
                </div>

                <div className="flex items-center gap-2 flex-1">
                  <Icon className={`w-4 h-4 ${isComplete || isCurrent ? stage.color : 'text-gray-300'}`} />
                  <span className={`text-sm ${isCurrent ? 'font-medium text-gray-900' : isComplete ? 'text-gray-600' : 'text-gray-400'}`}>
                    {stage.label}
                  </span>
                </div>

                {isComplete && <span className="text-xs text-emerald-600 font-medium">Done</span>}
                {isCurrent && <span className="text-xs text-indigo-600 font-medium animate-pulse">Active</span>}
              </div>
            );
          })}
        </div>

        {/* Progress */}
        <div className="mt-4 pt-4 border-t border-gray-100">
          <div className="flex justify-between text-xs text-gray-500 mb-1">
            <span>Progress</span>
            <span>{Math.min(Math.round((currentStageIndex / LOADING_STAGES.length) * 100), 100)}%</span>
          </div>
          <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
            <div 
              className="h-full bg-indigo-500 rounded-full transition-all duration-500"
              style={{ width: `${Math.min((currentStageIndex / LOADING_STAGES.length) * 100, 100)}%` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
