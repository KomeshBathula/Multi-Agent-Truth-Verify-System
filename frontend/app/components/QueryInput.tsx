'use client';

import { useState, useCallback, useRef, useEffect } from 'react';
import { Send, Zap, MessageSquare, Shield, Loader2 } from 'lucide-react';
import { ProcessingMode } from '@/app/types';

interface QueryInputProps {
  onSubmit: (query: string, mode: ProcessingMode) => void;
  isLoading: boolean;
}

const MODE_CONFIG = {
  fast: {
    icon: <Zap className="w-4 h-4" />,
    label: 'Fast',
    description: 'Quick single-round (~10s)',
  },
  debate: {
    icon: <MessageSquare className="w-4 h-4" />,
    label: 'Debate',
    description: 'Full adversarial reasoning (~30s)',
  },
  strict: {
    icon: <Shield className="w-4 h-4" />,
    label: 'Strict',
    description: 'Maximum scrutiny (~45s)',
  },
};

const EXAMPLE_QUERIES = [
  "Is the Earth flat?",
  "Will AI replace programmers by 2030?",
  "Is recursion always better than iteration?",
  "Does drinking 8 glasses of water daily improve health?",
];

export default function QueryInput({ onSubmit, isLoading }: QueryInputProps) {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState<ProcessingMode>('debate');
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  
  const MAX_CHARS = 500;

  const handleSubmit = useCallback((e?: React.FormEvent) => {
    e?.preventDefault();
    if (query.trim() && !isLoading && query.length <= MAX_CHARS) {
      onSubmit(query, mode);
    }
  }, [query, mode, isLoading, onSubmit]);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
    }
  }, [query]);

  return (
    <div className="space-y-4">
      {/* Mode Selector */}
      <div className="flex items-center justify-center gap-2">
        {(Object.keys(MODE_CONFIG) as ProcessingMode[]).map((m) => {
          const config = MODE_CONFIG[m];
          const isActive = mode === m;
          
          return (
            <button
              key={m}
              onClick={() => setMode(m)}
              disabled={isLoading}
              title={config.description}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                isActive 
                  ? 'bg-indigo-600 text-white shadow-md' 
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
            >
              {config.icon}
              {config.label}
            </button>
          );
        })}
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="relative">
        <div className="flex gap-3">
          <textarea
            ref={textareaRef}
            value={query}
            onChange={(e) => setQuery(e.target.value.slice(0, MAX_CHARS))}
            onKeyDown={handleKeyDown}
            placeholder="Enter a claim or question to verify..."
            disabled={isLoading}
            className="flex-1 px-4 py-3 rounded-xl border border-gray-300 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100 outline-none resize-none text-gray-900 placeholder-gray-400 disabled:bg-gray-50 disabled:cursor-not-allowed min-h-[48px] max-h-[120px]"
            rows={1}
          />
          <button
            type="submit"
            disabled={isLoading || !query.trim()}
            className="px-5 py-3 bg-indigo-600 text-white rounded-xl hover:bg-indigo-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 font-medium"
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <>
                <Send className="w-5 h-5" />
                <span className="hidden sm:inline">Verify</span>
              </>
            )}
          </button>
        </div>
        
        {/* Character count */}
        <div className="flex justify-between items-center mt-2 text-xs text-gray-400">
          <span>{query.length}/{MAX_CHARS}</span>
          <span>Press Enter to submit</span>
        </div>
      </form>

      {/* Examples */}
      {!isLoading && !query && (
        <div className="flex flex-wrap gap-2 justify-center">
          {EXAMPLE_QUERIES.map((example, idx) => (
            <button
              key={idx}
              onClick={() => setQuery(example)}
              className="px-3 py-1.5 text-sm text-gray-600 bg-gray-100 hover:bg-gray-200 rounded-full transition-colors"
            >
              {example}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
