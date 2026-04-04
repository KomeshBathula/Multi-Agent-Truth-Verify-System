'use client';

import { useState } from 'react';
import { 
  Sparkles, Terminal, Info, 
  BrainCircuit, AlertOctagon, RefreshCcw,
  ChevronDown, BarChart3, Shield, Zap, Scale,
  CheckCircle2, XCircle, AlertTriangle, CircleDashed,
  User, ShieldAlert, Database, ExternalLink, Copy, Check
} from 'lucide-react';
import { VerificationResponse, ProcessingMode } from '@/app/types';
import { APIClient, QueryCache } from '@/app/lib/api';
import QueryInput from '@/app/components/QueryInput';
import LoadingState from '@/app/components/LoadingState';
import AnalyticsDashboard from '@/app/components/AnalyticsDashboard';

// Simple Confidence Badge
function ConfidenceBadge({ score, level }: { score: number; level: string }) {
  const getColor = () => {
    if (level === 'high') return 'bg-emerald-500';
    if (level === 'moderate' || level === 'medium') return 'bg-amber-500';
    return 'bg-red-500';
  };
  
  return (
    <div className="flex items-center gap-3">
      <div className={`w-16 h-16 rounded-2xl ${getColor()} flex items-center justify-center text-white font-bold text-xl shadow-lg`}>
        {Math.round(score * 100)}%
      </div>
      <div>
        <div className="text-sm font-semibold text-gray-900 capitalize">{level} Confidence</div>
        <div className="text-xs text-gray-500">Truth probability score</div>
      </div>
    </div>
  );
}

// Collapsible Agent Section
function AgentSection({ 
  type, 
  title, 
  output, 
  reasoning,
  defaultOpen = false 
}: { 
  type: 'generator' | 'critic' | 'evidence' | 'judge';
  title: string;
  output: string;
  reasoning?: string;
  defaultOpen?: boolean;
}) {
  const [isOpen, setIsOpen] = useState(defaultOpen);
  
  const config = {
    generator: { icon: User, color: 'text-blue-600', bg: 'bg-blue-50', border: 'border-blue-200' },
    critic: { icon: ShieldAlert, color: 'text-red-600', bg: 'bg-red-50', border: 'border-red-200' },
    evidence: { icon: Database, color: 'text-emerald-600', bg: 'bg-emerald-50', border: 'border-emerald-200' },
    judge: { icon: Scale, color: 'text-amber-600', bg: 'bg-amber-50', border: 'border-amber-200' },
  }[type];
  
  const Icon = config.icon;
  
  return (
    <div className={`border ${config.border} rounded-xl overflow-hidden`}>
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className={`w-full flex items-center justify-between p-4 ${config.bg} hover:brightness-95 transition-all`}
      >
        <div className="flex items-center gap-3">
          <Icon className={`w-5 h-5 ${config.color}`} />
          <span className={`font-semibold ${config.color}`}>{title}</span>
        </div>
        <ChevronDown className={`w-5 h-5 ${config.color} transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      </button>
      
      {isOpen && (
        <div className="p-4 bg-white space-y-3">
          <p className="text-gray-800 leading-relaxed">{output}</p>
          {reasoning && (
            <details className="group">
              <summary className="text-xs font-medium text-gray-500 cursor-pointer hover:text-gray-700">
                View detailed reasoning...
              </summary>
              <div className="mt-2 p-3 bg-gray-50 rounded-lg text-sm text-gray-600 leading-relaxed max-h-64 overflow-y-auto">
                {reasoning}
              </div>
            </details>
          )}
        </div>
      )}
    </div>
  );
}

// Claim Card
function ClaimCard({ 
  claim, 
  status, 
  importance,
  confidence,
  evidence,
  sources 
}: { 
  claim: string;
  status: string;
  importance?: string;
  confidence?: number;
  evidence?: string;
  sources?: string[];
}) {
  const [showDetails, setShowDetails] = useState(false);
  
  const statusConfig: Record<string, { icon: React.ElementType; color: string; bg: string; label: string }> = {
    SUPPORTED: { icon: CheckCircle2, color: 'text-emerald-600', bg: 'bg-emerald-50', label: 'Supported' },
    PARTIALLY_SUPPORTED: { icon: CheckCircle2, color: 'text-teal-600', bg: 'bg-teal-50', label: 'Partial' },
    UNSUPPORTED: { icon: XCircle, color: 'text-red-600', bg: 'bg-red-50', label: 'Unsupported' },
    CONFLICTING: { icon: AlertTriangle, color: 'text-orange-600', bg: 'bg-orange-50', label: 'Conflicting' },
    INSUFFICIENT: { icon: CircleDashed, color: 'text-gray-500', bg: 'bg-gray-50', label: 'Insufficient' },
  };
  
  const config = statusConfig[status] || statusConfig.INSUFFICIENT;
  const Icon = config.icon;
  
  return (
    <div className={`p-4 rounded-xl border border-gray-200 ${config.bg} space-y-3`}>
      <div className="flex items-start justify-between gap-3">
        <p className="text-gray-900 font-medium flex-1">{claim}</p>
        <div className={`flex items-center gap-1.5 px-2 py-1 rounded-full text-xs font-semibold ${config.color} bg-white shadow-sm`}>
          <Icon className="w-3.5 h-3.5" />
          {config.label}
        </div>
      </div>
      
      {confidence !== undefined && (
        <div className="flex items-center gap-2">
          <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
            <div 
              className={`h-full rounded-full transition-all ${
                confidence >= 0.7 ? 'bg-emerald-500' : 
                confidence >= 0.4 ? 'bg-amber-500' : 'bg-red-500'
              }`}
              style={{ width: `${confidence * 100}%` }}
            />
          </div>
          <span className="text-xs text-gray-500">{Math.round(confidence * 100)}%</span>
        </div>
      )}
      
      {(evidence || (sources && sources.length > 0)) && (
        <button 
          onClick={() => setShowDetails(!showDetails)}
          className="text-xs text-gray-500 hover:text-gray-700 underline"
        >
          {showDetails ? 'Hide details' : 'Show evidence & sources'}
        </button>
      )}
      
      {showDetails && (
        <div className="space-y-2 pt-2 border-t border-gray-200">
          {evidence && (
            <p className="text-sm text-gray-600 italic">&ldquo;{evidence}&rdquo;</p>
          )}
          {sources && sources.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {sources.slice(0, 3).map((s, i) => (
                <span key={i} className="text-xs px-2 py-0.5 bg-white rounded border border-gray-200 text-gray-500 truncate max-w-[150px]">
                  {s}
                </span>
              ))}
              {sources.length > 3 && (
                <span className="text-xs text-gray-400">+{sources.length - 3} more</span>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// Final Answer Card
function FinalAnswerCard({ answer, confidence, reason }: { answer: string; confidence: number; reason: string }) {
  const [copied, setCopied] = useState(false);
  
  const handleCopy = () => {
    navigator.clipboard.writeText(answer);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };
  
  return (
    <div className="bg-gradient-to-br from-indigo-600 to-purple-700 rounded-2xl p-6 text-white shadow-xl">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Scale className="w-5 h-5" />
          <span className="font-semibold">Final Synthesized Answer</span>
        </div>
        <button 
          onClick={handleCopy}
          className="p-2 hover:bg-white/10 rounded-lg transition-colors"
          title="Copy answer"
        >
          {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
        </button>
      </div>
      
      <p className="text-lg leading-relaxed mb-4">{answer}</p>
      
      <div className="flex items-center gap-4 pt-4 border-t border-white/20">
        <div className="flex items-center gap-2">
          <div className={`w-10 h-10 rounded-xl flex items-center justify-center font-bold ${
            confidence >= 0.7 ? 'bg-emerald-500' : 
            confidence >= 0.4 ? 'bg-amber-500' : 'bg-red-500'
          }`}>
            {Math.round(confidence * 100)}%
          </div>
        </div>
        <p className="text-sm text-white/80 flex-1">{reason}</p>
      </div>
    </div>
  );
}

export default function Home() {
  const [query, setQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<VerificationResponse | null>(null);
  const [showAnalytics, setShowAnalytics] = useState(false);

  const handleVerify = async (submittedQuery: string, mode: ProcessingMode) => {
    setQuery(submittedQuery);
    setIsLoading(true);
    setError(null);
    setResult(null);

    if (QueryCache.has(submittedQuery)) {
      setResult(QueryCache.get(submittedQuery)!);
      setIsLoading(false);
      return;
    }

    try {
      const response = await APIClient.verify({ query: submittedQuery, mode });
      setResult(response);
      QueryCache.set(submittedQuery, response);
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to verify. Please check if backend is running.';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
              <BrainCircuit className="text-white w-5 h-5" />
            </div>
            <span className="font-bold text-gray-900">Truth Verifier</span>
          </div>
          
          <div className="flex items-center gap-3">
            <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 text-xs font-medium">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              Online
            </div>
            <button 
              onClick={() => setShowAnalytics(true)}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors text-gray-500 hover:text-gray-700"
            >
              <BarChart3 className="w-5 h-5" />
            </button>
            <button className="p-2 hover:bg-gray-100 rounded-lg transition-colors text-gray-500 hover:text-gray-700">
              <Info className="w-5 h-5" />
            </button>
          </div>
        </div>
      </nav>

      {showAnalytics && <AnalyticsDashboard onClose={() => setShowAnalytics(false)} />}

      {/* Hero */}
      <section className="bg-white border-b border-gray-200">
        <div className="max-w-3xl mx-auto px-4 py-12 text-center">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-indigo-50 text-indigo-700 text-xs font-medium mb-4">
            <Sparkles className="w-3.5 h-3.5" />
            Multi-Agent Verification
          </div>
          <h1 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-3">
            Verify claims with AI debate
          </h1>
          <p className="text-gray-500 max-w-xl mx-auto">
            Our system uses multiple AI agents to challenge, critique, and validate information through adversarial reasoning.
          </p>
        </div>
        
        <div className="max-w-3xl mx-auto px-4 pb-8">
          <QueryInput onSubmit={handleVerify} isLoading={isLoading} />
        </div>
      </section>

      {/* Loading */}
      {isLoading && <LoadingState />}
      
      {/* Error */}
      {error && (
        <div className="max-w-3xl mx-auto px-4 py-8">
          <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center">
            <AlertOctagon className="w-10 h-10 text-red-500 mx-auto mb-3" />
            <h3 className="font-semibold text-red-900 mb-1">Verification Failed</h3>
            <p className="text-sm text-red-700 mb-4">{error}</p>
            <button 
              onClick={() => handleVerify(query, 'debate')}
              className="inline-flex items-center gap-2 px-4 py-2 bg-red-600 text-white rounded-lg font-medium hover:bg-red-700 transition-colors"
            >
              <RefreshCcw className="w-4 h-4" />
              Retry
            </button>
          </div>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="max-w-3xl mx-auto px-4 py-8 space-y-6">
          {/* Query Header */}
          <div className="bg-white rounded-xl border border-gray-200 p-4">
            <div className="flex items-start justify-between gap-4">
              <div className="flex-1">
                <div className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">Query</div>
                <h2 className="text-xl font-semibold text-gray-900">{result.query}</h2>
              </div>
              <ConfidenceBadge score={result.confidence_score} level={result.confidence_level} />
            </div>
          </div>

          {/* Final Answer */}
          <FinalAnswerCard 
            answer={result.final_answer} 
            confidence={result.confidence_score}
            reason={result.confidence_reason}
          />

          {/* Pipeline Phases */}
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            <div className="p-4 border-b border-gray-100 bg-gray-50">
              <div className="flex items-center gap-2">
                <Zap className="w-4 h-4 text-indigo-600" />
                <span className="font-semibold text-gray-900">Round 1: Initial Analysis</span>
              </div>
            </div>
            <div className="p-4 space-y-3">
              <AgentSection 
                type="generator"
                title="Generator Agent"
                output={result.round_1_output?.generator_output.output || "No output"}
                reasoning={result.round_1_output?.generator_output.reasoning}
                defaultOpen={true}
              />
              <AgentSection 
                type="critic"
                title="Critic Agent"
                output={result.round_1_output?.critic_output.output || "No output"}
                reasoning={result.round_1_output?.critic_output.reasoning}
              />
              <AgentSection 
                type="evidence"
                title="Evidence Agent"
                output={result.round_1_output?.evidence_output.output || "No output"}
                reasoning={result.round_1_output?.evidence_output.reasoning}
              />
            </div>
          </div>

          {/* Round 2 */}
          {result.round_2_output && (
            <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
              <div className="p-4 border-b border-gray-100 bg-indigo-50">
                <div className="flex items-center gap-2">
                  <Shield className="w-4 h-4 text-indigo-600" />
                  <span className="font-semibold text-gray-900">Round 2: Iterative Refinement</span>
                </div>
              </div>
              <div className="p-4 space-y-3">
                <AgentSection 
                  type="generator"
                  title="Generator Agent (Revised)"
                  output={result.round_2_output.generator_output.output}
                  reasoning={result.round_2_output.generator_output.reasoning}
                  defaultOpen={true}
                />
                <AgentSection 
                  type="critic"
                  title="Critic Agent (Re-evaluation)"
                  output={result.round_2_output.critic_output.output}
                  reasoning={result.round_2_output.critic_output.reasoning}
                />
                <AgentSection 
                  type="evidence"
                  title="Evidence Agent (Updated)"
                  output={result.round_2_output.evidence_output.output}
                  reasoning={result.round_2_output.evidence_output.reasoning}
                />
              </div>
            </div>
          )}

          {/* Claims Analysis */}
          {result.claims_analysis && result.claims_analysis.length > 0 && (
            <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
              <div className="p-4 border-b border-gray-100 bg-emerald-50">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Database className="w-4 h-4 text-emerald-600" />
                    <span className="font-semibold text-gray-900">Claim Analysis</span>
                  </div>
                  <span className="text-xs text-gray-500">{result.claims_analysis.length} claims analyzed</span>
                </div>
              </div>
              <div className="p-4 space-y-3">
                {result.claims_analysis.map((claim, i) => (
                  <ClaimCard 
                    key={i}
                    claim={claim.claim}
                    status={claim.status}
                    importance={claim.importance}
                    confidence={claim.confidence}
                    evidence={claim.evidence}
                    sources={claim.sources}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Sources */}
          {result.sources_used && result.sources_used.length > 0 && (
            <div className="bg-white rounded-xl border border-gray-200 p-4">
              <div className="flex items-center justify-between mb-3">
                <span className="font-semibold text-gray-900">Sources Used</span>
                <span className="text-xs text-gray-500">{result.sources_used.length} sources</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {result.sources_used.map((source, i) => (
                  <div 
                    key={i}
                    className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-50 rounded-lg border border-gray-200 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                  >
                    <ExternalLink className="w-3.5 h-3.5 text-gray-400" />
                    <span className="truncate max-w-[200px]">{source}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Stats Footer */}
          <div className="grid grid-cols-3 gap-3">
            <div className="bg-white rounded-xl border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-gray-900">{result.memory_hits}</div>
              <div className="text-xs text-gray-500">Memory Hits</div>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-gray-900">{result.claims_analysis?.length || 0}</div>
              <div className="text-xs text-gray-500">Claims</div>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-gray-900">{result.sources_used?.length || 0}</div>
              <div className="text-xs text-gray-500">Sources</div>
            </div>
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white mt-auto">
        <div className="max-w-5xl mx-auto px-4 py-6 flex flex-col sm:flex-row justify-between items-center gap-4">
          <div className="flex items-center gap-2 text-sm text-gray-600">
            <BrainCircuit className="w-4 h-4" />
            <span>Truth Verifier Protocol</span>
          </div>
          <div className="flex items-center gap-4 text-sm text-gray-500">
            <button onClick={() => setShowAnalytics(true)} className="hover:text-gray-700">Analytics</button>
            <a href="#" className="hover:text-gray-700">Docs</a>
            <a href="#" className="hover:text-gray-700">GitHub</a>
          </div>
        </div>
      </footer>
    </main>
  );
}
