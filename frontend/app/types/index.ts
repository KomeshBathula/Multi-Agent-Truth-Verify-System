// Backend API response types

export interface ClaimAnalysis {
  claim: string;
  status: string;
  importance: string;
  evidence: string;
  sources: string[];
  confidence: number;
}

export interface AgentResponse {
  agent: string;
  output: string;
  reasoning?: string;
  metadata: Record<string, unknown>;
}

export interface RoundOutput {
  round_number: number;
  generator_output: AgentResponse;
  critic_output: AgentResponse;
  evidence_output: AgentResponse;
  claims_analysis: ClaimAnalysis[];
}

export interface EvidenceSummary {
  supported_claims: string[];
  unsupported_claims: string[];
  conflicting_claims: string[];
  insufficient_claims: string[];
  sources_used: string[];
  evidence_count: number;
  knowledge_gaps?: string;
  total_claims: number;
  support_ratio: number;
}

export interface ImprovementSummary {
  round1_quality: string;
  round2_quality: string;
  improvement_level: 'SIGNIFICANT' | 'SOME' | 'NONE' | 'REGRESSION' | 'UNKNOWN';
  flaws_resolved: number;
  flaws_unresolved: number;
  new_flaws_found: number;
  key_changes: string[];
  r1_unsupported_claims: number;
  r2_unsupported_claims: number;
  unsupported_reduction: number;
  r1_supported_ratio: number;
  r2_supported_ratio: number;
  support_improvement: number;
  evidence_consistency_score: number;
  real_improvement_score: number;
}

export interface ConfidenceBreakdown {
  claim_evidence: number;
  critic_penalty: number;
  agreement_bonus: number;
  retrieval_bonus: number;
  round_improvement: number;
  knowledge_gaps: number;
  evidence_contribution: number;
  other_factors: Record<string, number>;
  confidence_cap_applied?: string;
}

export type ConfidenceLevel = 'low' | 'moderate' | 'high' | 'very-low' | 'very-high';

export interface VerificationResponse {
  query: string;
  final_answer: string;
  confidence_score: number;
  confidence_level: ConfidenceLevel;
  confidence_reason: string;
  round_1_output?: RoundOutput;
  round_2_output?: RoundOutput;
  claims_analysis: ClaimAnalysis[];
  improvement_summary?: ImprovementSummary;
  evidence_summary?: EvidenceSummary;
  sources_used: string[];
  agent_outputs: AgentResponse[];
  reasoning_trace?: string;
  memory_hits: number;
  confidence_breakdown?: ConfidenceBreakdown;
}

export type ProcessingMode = 'strict' | 'fast' | 'debate';

export interface QueryRequest {
  query: string;
  mode?: ProcessingMode;
}
