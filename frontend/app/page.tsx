'use client';

import { useState } from 'react';
import { 
  Sparkles, ShieldCheck, Scale, History, Terminal, Info, 
  ExternalLink, BrainCircuit, Microscope, AlertOctagon, RefreshCcw, Database
} from 'lucide-react';
import { VerificationResponse, ProcessingMode } from '@/app/types';
import { APIClient, QueryCache } from '@/app/lib/api';
import QueryInput from '@/app/components/QueryInput';
import AgentCard from '@/app/components/AgentCard';
import ClaimAnalysis from '@/app/components/ClaimAnalysis';
import ConfidenceMeter from '@/app/components/ConfidenceMeter';
import RoundComparison from '@/app/components/RoundComparison';
import LoadingState from '@/app/components/LoadingState';

export default function Home() {
  const [query, setQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<VerificationResponse | null>(null);
  const [activeTab, setActiveTab] = useState<'visual' | 'reasoning'>('visual');

  const handleVerify = async (submittedQuery: string, mode: ProcessingMode) => {
    setQuery(submittedQuery);
    setIsLoading(true);
    setError(null);
    setResult(null);

    // Check Cache
    if (QueryCache.has(submittedQuery)) {
      setResult(QueryCache.get(submittedQuery)!);
      setIsLoading(false);
      return;
    }

    try {
      const response = await APIClient.verify({ query: submittedQuery, mode });
      setResult(response);
      QueryCache.set(submittedQuery, response);
    } catch (err: any) {
      setError(err.message || 'Failed to verify. Please check if backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-white text-gray-900 selection:bg-purple-100 selection:text-purple-900">
      {/* Dynamic Header Background */}
      <div className="fixed top-0 inset-x-0 h-[500px] bg-gradient-to-b from-gray-50/80 to-transparent -z-10 pointer-events-none" />
      
      {/* Navigation */}
      <nav className="border-b border-gray-100 bg-white/50 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-xl flex items-center justify-center shadow-lg shadow-purple-200">
              <BrainCircuit className="text-white w-6 h-6" />
            </div>
            <div>
              <h1 className="text-lg font-black tracking-tighter uppercase">Truth Verifier</h1>
              <p className="text-[10px] font-bold text-gray-400 tracking-widest leading-none">Multi-Agent AI Protocol</p>
            </div>
          </div>
          
          <div className="hidden md:flex items-center gap-6">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-gray-100 border border-gray-200 text-[10px] font-bold text-gray-600 uppercase tracking-widest">
              <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
              Core Engine Online
            </div>
            <button className="text-gray-400 hover:text-gray-600 transition-colors">
              <Terminal className="w-5 h-5" />
            </button>
            <button className="text-gray-400 hover:text-gray-600 transition-colors">
              <Info className="w-5 h-5" />
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-20 pb-12 px-6">
        <div className="max-w-4xl mx-auto text-center space-y-6">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-indigo-50 border border-indigo-100 text-indigo-600 text-xs font-bold uppercase tracking-widest shadow-sm">
            <Sparkles className="w-3.5 h-3.5" />
            Phase 4 Iterative Reasoning Active
          </div>
          <h2 className="text-5xl md:text-7xl font-black tracking-tight leading-[0.9] text-gray-900">
            Verify Truth with <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-purple-600">Adversarial</span> AI.
          </h2>
          <p className="text-lg text-gray-500 max-w-2xl mx-auto leading-relaxed font-medium">
            Don't trust single-shot AI answers. Our multi-agent system extracts claims, 
            scrutinizes reasoning, and validates with grounded evidence across multiple rounds.
          </p>
        </div>

        <div className="mt-12">
          <QueryInput onSubmit={handleVerify} isLoading={isLoading} />
        </div>
      </section>

      {/* Loading & Error States */}
      {isLoading && <LoadingState />}
      
      {error && (
        <div className="max-w-2xl mx-auto px-6 py-12">
          <div className="bg-red-50 border-2 border-red-100 rounded-3xl p-8 flex flex-col items-center text-center space-y-4">
            <div className="p-4 bg-red-100 rounded-full text-red-600">
              <AlertOctagon className="w-12 h-12" />
            </div>
            <div className="space-y-2">
              <h3 className="text-2xl font-black text-red-900 uppercase tracking-tight">System Protocol Error</h3>
              <p className="text-red-700 font-medium">{error}</p>
            </div>
            <button 
              onClick={() => handleVerify(query, 'debate')}
              className="flex items-center gap-2 px-6 py-3 bg-red-600 text-white rounded-2xl font-bold hover:bg-red-700 transition-all shadow-lg shadow-red-200"
            >
              <RefreshCcw className="w-5 h-5" />
              Retrying Sequence
            </button>
          </div>
        </div>
      )}

      {/* Results View */}
      {result && (
        <section className="max-w-7xl mx-auto px-6 pb-24 space-y-12">
          {/* Result Header */}
          <div className="flex flex-col md:flex-row justify-between items-end gap-6 pt-12 border-t border-gray-100">
            <div className="space-y-2 flex-1">
              <div className="flex items-center gap-2 text-[10px] font-black uppercase tracking-widest text-indigo-500">
                <Microscope className="w-4 h-4" />
                Inquiry Target
              </div>
              <h3 className="text-3xl font-black tracking-tight text-gray-900">"{result.query}"</h3>
            </div>
            
            <div className="flex bg-gray-100 p-1 rounded-xl border border-gray-200">
              <button 
                onClick={() => setActiveTab('visual')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-widest transition-all ${activeTab === 'visual' ? 'bg-white text-indigo-600 shadow-sm' : 'text-gray-500 hover:text-gray-700'}`}
              >
                <BrainCircuit className="w-4 h-4" />
                Pipeline Map
              </button>
              <button 
                onClick={() => setActiveTab('reasoning')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-widest transition-all ${activeTab === 'reasoning' ? 'bg-white text-indigo-600 shadow-sm' : 'text-gray-500 hover:text-gray-700'}`}
              >
                <Terminal className="w-4 h-4" />
                Trace Log
              </button>
            </div>
          </div>

          {activeTab === 'visual' ? (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-12">
              {/* Left Column: Rounds & Agents */}
              <div className="lg:col-span-8 space-y-12">
                
                {/* Round 1 */}
                <div className="space-y-8">
                  <div className="flex items-center gap-4">
                    <div className="w-full h-px bg-gray-100 flex-1" />
                    <div className="px-6 py-2 bg-slate-900 rounded-full text-[10px] font-black uppercase tracking-[0.2em] text-white shadow-xl shadow-slate-200">
                      Phase A: Adversarial Evaluation (Round 1)
                    </div>
                    <div className="w-full h-px bg-gray-100 flex-1" />
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <AgentCard 
                      type="generator" 
                      title="Generator Agent (R1)" 
                      content={result.round_1_output?.generator_output.output || ""} 
                      reasoning={result.round_1_output?.generator_output.reasoning || ""}
                    />
                    <AgentCard 
                      type="critic" 
                      title="Critic Agent (R1)" 
                      content={result.round_1_output?.critic_output.output || ""} 
                      reasoning={result.round_1_output?.critic_output.reasoning || ""}
                    />
                  </div>
                  
                  {/* Round 1 Claims */}
                  <div className="space-y-4">
                    <div className="flex items-center gap-2 px-3 py-1 bg-green-50 rounded-lg w-fit">
                      <Database className="w-3.5 h-3.5 text-green-600" />
                      <span className="text-[10px] font-black uppercase tracking-widest text-green-700">Claim Analysis (R1)</span>
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      {result.round_1_output?.claims_analysis.map((analysis, i) => (
                        <ClaimAnalysis 
                          key={i} 
                          text={analysis.claim} 
                          status={analysis.status as any} 
                          evidence={analysis.evidence}
                          sources={analysis.sources}
                        />
                      ))}
                    </div>
                  </div>
                </div>

                {/* Round 2 */}
                {result.round_2_output && (
                  <div className="space-y-8 pt-12">
                    <div className="flex items-center gap-4">
                      <div className="w-full h-px bg-indigo-100 flex-1" />
                      <div className="px-6 py-2 bg-indigo-600 rounded-full text-[10px] font-black uppercase tracking-[0.2em] text-white shadow-xl shadow-indigo-200">
                        Phase B: Iterative Refinement (Round 2)
                      </div>
                      <div className="w-full h-px bg-indigo-100 flex-1" />
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <AgentCard 
                        type="generator" 
                        title="Generator Agent (R2)" 
                        content={result.round_2_output.generator_output.output} 
                        reasoning={result.round_2_output.generator_output.reasoning || ""}
                      />
                      <AgentCard 
                        type="critic" 
                        title="Critic Agent (R2)" 
                        content={result.round_2_output.critic_output.output} 
                        reasoning={result.round_2_output.critic_output.reasoning || ""}
                      />
                    </div>

                    {/* Round 2 Claims */}
                    <div className="space-y-4">
                      <div className="flex items-center gap-2 px-3 py-1 bg-green-50 rounded-lg w-fit">
                        <Database className="w-3.5 h-3.5 text-green-600" />
                        <span className="text-[10px] font-black uppercase tracking-widest text-green-700">Final Claim Analysis (R2)</span>
                      </div>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        {result.round_2_output.claims_analysis.map((analysis, i) => (
                          <ClaimAnalysis 
                            key={i} 
                            text={analysis.claim} 
                            status={analysis.status as any} 
                            evidence={analysis.evidence}
                            sources={analysis.sources}
                          />
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                {/* Synthesis Section */}
                <div className="pt-12">
                  <div className="flex items-center gap-4 mb-8">
                    <div className="w-full h-px bg-yellow-100 flex-1" />
                    <div className="px-6 py-2 bg-yellow-500 rounded-full text-[10px] font-black uppercase tracking-[0.2em] text-white shadow-xl shadow-yellow-100">
                      Phase C: Final Synthesis
                    </div>
                    <div className="w-full h-px bg-yellow-100 flex-1" />
                  </div>
                  
                  <div className="space-y-8">
                    <AgentCard 
                      type="judge" 
                      title="Judge Agent" 
                      content={result.final_answer} 
                      reasoning={result.confidence_reason}
                    />
                  </div>
                </div>
              </div>

              {/* Right Column: Statistics & Confidence */}
              <div className="lg:col-span-4 space-y-8">
                <div className="sticky top-24 space-y-8">
                  {result.confidence_breakdown && (
                    <ConfidenceMeter 
                      score={result.confidence_score} 
                      level={result.confidence_level} 
                      reason={result.confidence_reason}
                      breakdown={result.confidence_breakdown}
                    />
                  )}

                  {result.improvement_summary && (
                    <RoundComparison summary={result.improvement_summary} />
                  )}

                  {/* Sources Panel */}
                  <div className="bg-gray-900 rounded-3xl p-6 text-white shadow-2xl shadow-gray-200">
                    <div className="flex items-center justify-between mb-6">
                      <div className="flex items-center gap-2">
                        <History className="w-5 h-5 text-indigo-400" />
                        <h4 className="font-black uppercase tracking-widest text-xs">Knowledge Sources</h4>
                      </div>
                      <span className="px-2 py-0.5 rounded-full bg-white/10 text-[10px] font-black uppercase tracking-widest border border-white/10">
                        {result.sources_used.length} Sources
                      </span>
                    </div>
                    <div className="space-y-3">
                      {result.sources_used.map((source, i) => (
                        <div key={i} className="flex items-center justify-between p-3 bg-white/5 rounded-xl border border-white/5 hover:bg-white/10 transition-colors group cursor-pointer">
                          <span className="text-xs font-medium text-gray-300 truncate max-w-[200px]">{source}</span>
                          <ExternalLink className="w-3.5 h-3.5 text-gray-500 group-hover:text-white transition-colors" />
                        </div>
                      ))}
                      {result.sources_used.length === 0 && (
                        <p className="text-xs text-gray-500 italic text-center py-4">No external evidence found in knowledge base.</p>
                      )}
                    </div>
                  </div>

                  {/* Metadata Stats */}
                  <div className="grid grid-cols-2 gap-4">
                    <div className="p-4 bg-gray-50 rounded-2xl border border-gray-100 text-center space-y-1">
                      <span className="text-2xl font-black text-gray-900">{result.memory_hits}</span>
                      <span className="block text-[8px] font-black uppercase tracking-widest text-gray-400">Memory Hits</span>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-2xl border border-gray-100 text-center space-y-1">
                      <span className="text-2xl font-black text-gray-900">v4.0</span>
                      <span className="block text-[8px] font-black uppercase tracking-widest text-gray-400">Engine Version</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            /* Trace Log View */
            <div className="max-w-4xl mx-auto">
              <div className="bg-slate-900 rounded-3xl p-8 font-mono text-sm text-green-400 overflow-x-auto shadow-2xl">
                <div className="flex items-center gap-2 mb-8 pb-4 border-b border-white/10">
                  <div className="w-3 h-3 rounded-full bg-red-500" />
                  <div className="w-3 h-3 rounded-full bg-yellow-500" />
                  <div className="w-3 h-3 rounded-full bg-green-500" />
                  <span className="ml-4 text-xs font-bold text-white/50 uppercase tracking-[0.3em]">System Execution Trace</span>
                </div>
                <div className="space-y-4 whitespace-pre-wrap">
                  {result.reasoning_trace || "No execution trace available for this session."}
                </div>
              </div>
            </div>
          )}
        </section>
      )}

      {/* Footer */}
      <footer className="border-t border-gray-100 py-12 px-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-center gap-8">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gray-900 rounded-lg flex items-center justify-center">
              <BrainCircuit className="text-white w-5 h-5" />
            </div>
            <span className="font-black uppercase tracking-tighter text-sm">Truth Verifier Protocol</span>
          </div>
          <p className="text-xs font-medium text-gray-400 uppercase tracking-widest">
            Iterative reasoning via multi-agent adversarial evaluation.
          </p>
          <div className="flex items-center gap-6">
            <a href="#" className="text-xs font-bold text-gray-400 hover:text-gray-900 uppercase tracking-widest transition-colors">Documentation</a>
            <a href="#" className="text-xs font-bold text-gray-400 hover:text-gray-900 uppercase tracking-widest transition-colors">API Keys</a>
            <a href="#" className="text-xs font-bold text-gray-400 hover:text-gray-900 uppercase tracking-widest transition-colors">GitHub</a>
          </div>
        </div>
      </footer>
    </main>
  );
}
