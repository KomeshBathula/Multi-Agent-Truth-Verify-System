'use client';

import { useState } from 'react';
import { Send, Sparkles } from 'lucide-react';
import { ProcessingMode } from '@/app/types';

interface QueryInputProps {
  onSubmit: (query: string, mode: ProcessingMode) => void;
  isLoading: boolean;
}

export default function QueryInput({ onSubmit, isLoading }: QueryInputProps) {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState<ProcessingMode>('debate');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() && !isLoading) {
      onSubmit(query, mode);
    }
  };

  const exampleQueries = [
    "Is 2 + 2 = 5?",
    "Will AI replace programmers?",
    "Is recursion always better than iteration?",
    "Does ChatGPT always give accurate answers?"
  ];

  return (
    <div className="w-full max-w-4xl mx-auto space-y-4">
      {/* Mode Selector */}
      <div className="flex gap-2 justify-center">
        <button
          onClick={() => setMode('fast')}
          disabled={isLoading}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
            mode === 'fast'
              ? 'bg-blue-600 text-white shadow-lg'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          ⚡ Fast Mode
        </button>
        <button
          onClick={() => setMode('debate')}
          disabled={isLoading}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
            mode === 'debate'
              ? 'bg-purple-600 text-white shadow-lg'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          🎭 Debate Mode
        </button>
        <button
          onClick={() => setMode('strict')}
          disabled={isLoading}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
            mode === 'strict'
              ? 'bg-red-600 text-white shadow-lg'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          🔍 Strict Mode
        </button>
      </div>

      {/* Query Input */}
      <form onSubmit={handleSubmit} className="relative">
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask a question to verify... (e.g., 'Is the Earth flat?')"
          disabled={isLoading}
          className="w-full px-6 py-4 pr-16 rounded-2xl border-2 border-gray-200 focus:border-purple-500 focus:ring-2 focus:ring-purple-200 outline-none transition-all resize-none text-lg disabled:bg-gray-50 disabled:cursor-not-allowed"
          rows={3}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSubmit(e);
            }
          }}
        />
        <button
          type="submit"
          disabled={isLoading || !query.trim()}
          className="absolute right-3 bottom-3 p-3 bg-gradient-to-r from-purple-600 to-blue-600 text-white rounded-xl hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:shadow-none"
        >
          {isLoading ? (
            <Sparkles className="w-6 h-6 animate-spin" />
          ) : (
            <Send className="w-6 h-6" />
          )}
        </button>
      </form>

      {/* Mode Description */}
      <div className="text-center text-sm text-gray-600">
        {mode === 'fast' && (
          <p>⚡ <strong>Fast Mode:</strong> Single round, quick results</p>
        )}
        {mode === 'debate' && (
          <p>🎭 <strong>Debate Mode:</strong> Full multi-round reasoning with visualization</p>
        )}
        {mode === 'strict' && (
          <p>🔍 <strong>Strict Mode:</strong> Aggressive critic, maximum scrutiny</p>
        )}
      </div>

      {/* Example Queries */}
      {!isLoading && !query && (
        <div className="space-y-2">
          <p className="text-xs text-gray-500 text-center">Try an example:</p>
          <div className="flex flex-wrap gap-2 justify-center">
            {exampleQueries.map((example, idx) => (
              <button
                key={idx}
                onClick={() => setQuery(example)}
                className="px-3 py-1.5 text-sm bg-gray-50 hover:bg-gray-100 text-gray-700 rounded-lg border border-gray-200 transition-all"
              >
                {example}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
