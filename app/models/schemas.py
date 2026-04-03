"""
Data models and schemas for the Multi-Agent Truth Verifier system.

Phase 4 Enhancement: Multi-round and claim-level schemas.

This module defines all Pydantic models used for:
- API request/response validation
- Agent input/output structure
- Inter-agent communication
- Evidence and confidence tracking
- Multi-round debate tracking
- Claim-level analysis
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class UserQuery(BaseModel):
    """
    Schema for user input query.
    
    Attributes:
        query: The user's question or statement to verify
    """
    query: str = Field(
        ..., 
        min_length=1, 
        max_length=2000,
        description="The question or statement to verify"
    )


class AgentResponse(BaseModel):
    """
    Schema for individual agent responses.
    
    Attributes:
        agent: Name of the agent (generator, critic, evidence, judge)
        output: The agent's response/analysis
        reasoning: Optional reasoning trace for transparency
        metadata: Optional metadata for additional context
    """
    agent: str = Field(..., description="Agent identifier")
    output: str = Field(..., description="Agent's output")
    reasoning: Optional[str] = Field(None, description="Agent's reasoning process")
    metadata: Optional[dict] = Field(default_factory=dict, description="Additional metadata")


class ClaimAnalysis(BaseModel):
    """
    Schema for individual claim analysis (Phase 4).
    
    Each claim from the generator is verified separately.
    """
    claim: str = Field(..., description="The claim text")
    status: str = Field(..., description="SUPPORTED/UNSUPPORTED/CONFLICTING/INSUFFICIENT/PARTIALLY_SUPPORTED")
    importance: str = Field(default="major", description="critical/major/minor")
    evidence: str = Field(default="", description="Supporting/contradicting evidence")
    sources: List[str] = Field(default_factory=list, description="Sources used for verification")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="Confidence in this claim")


class RoundOutput(BaseModel):
    """
    Schema for a single round's output (Phase 4).
    
    Captures all agent outputs from one round of debate.
    """
    round_number: int = Field(..., description="Round number (1, 2, etc.)")
    generator_output: AgentResponse = Field(..., description="Generator's answer for this round")
    critic_output: AgentResponse = Field(..., description="Critic's analysis for this round")
    evidence_output: AgentResponse = Field(..., description="Evidence analysis for this round")
    claims_analysis: List[ClaimAnalysis] = Field(default_factory=list, description="Claim-level analysis")


class EvidenceSummary(BaseModel):
    """
    Schema for evidence summary from grounded retrieval.
    
    Phase 4: Now includes claim-level counts.
    """
    supported_claims: List[str] = Field(default_factory=list)
    unsupported_claims: List[str] = Field(default_factory=list)
    conflicting_claims: List[str] = Field(default_factory=list)
    insufficient_claims: List[str] = Field(default_factory=list, description="Claims with insufficient evidence")
    sources_used: List[str] = Field(default_factory=list)
    evidence_count: int = Field(default=0)
    knowledge_gaps: Optional[str] = Field(None)
    # Phase 4: Claim-level metrics
    total_claims: int = Field(default=0)
    support_ratio: float = Field(default=0.0, description="Ratio of supported claims")


class ConfidenceBreakdown(BaseModel):
    """
    Schema for computed confidence breakdown.
    
    Phase 4: Now includes claim-level breakdown.
    """
    claim_evidence: float = Field(default=0.0, description="Contribution from claim-level evidence")
    critic_penalty: float = Field(default=0.0, description="Penalty from critic findings")
    agreement_bonus: float = Field(default=0.0, description="Bonus for agent agreement")
    retrieval_bonus: float = Field(default=0.0, description="Bonus for evidence retrieval")
    round_improvement: float = Field(default=0.0, description="Bonus for improvement across rounds")
    knowledge_gaps: float = Field(default=0.0, description="Penalty for knowledge gaps")
    # Legacy fields for backward compatibility
    evidence_contribution: float = Field(default=0.0)
    other_factors: Dict[str, float] = Field(default_factory=dict)


class ImprovementSummary(BaseModel):
    """
    Schema for tracking improvement across rounds (Phase 4).
    
    Fix 5: Added real improvement metrics - not just "looks better".
    """
    round1_quality: str = Field(default="UNKNOWN", description="Round 1 quality assessment")
    round2_quality: str = Field(default="UNKNOWN", description="Round 2 quality assessment")
    improvement_level: str = Field(default="UNKNOWN", description="SIGNIFICANT/SOME/NONE/REGRESSION")
    flaws_resolved: int = Field(default=0)
    flaws_unresolved: int = Field(default=0)
    new_flaws_found: int = Field(default=0)
    key_changes: List[str] = Field(default_factory=list, description="Main changes made in Round 2")
    
    # Fix 5: Real improvement metrics
    r1_unsupported_claims: int = Field(default=0, description="Unsupported claims in Round 1")
    r2_unsupported_claims: int = Field(default=0, description="Unsupported claims in Round 2")
    unsupported_reduction: int = Field(default=0, description="How many unsupported claims were fixed")
    r1_supported_ratio: float = Field(default=0.0, description="Support ratio in Round 1")
    r2_supported_ratio: float = Field(default=0.0, description="Support ratio in Round 2")
    support_improvement: float = Field(default=0.0, description="Improvement in support ratio")
    evidence_consistency_score: float = Field(default=1.0, description="Consistency between R1 and R2 evidence")
    real_improvement_score: float = Field(default=0.0, description="Computed improvement score (0-1)")


class FinalResponse(BaseModel):
    """
    Schema for the final aggregated response from all agents.
    
    Phase 4 Enhancement:
    - Multi-round tracking (round_1_output, round_2_output)
    - Claim-level analysis
    - Improvement summary
    - More balanced confidence scoring
    
    Attributes:
        query: The original user query
        final_answer: The synthesized final answer from the Judge agent
        confidence_score: COMPUTED confidence level (0.0 to 1.0)
        confidence_level: Human-readable confidence level
        confidence_reason: Explanation of confidence calculation
        round_1_output: All Round 1 agent outputs
        round_2_output: All Round 2 agent outputs (refined)
        claims_analysis: Detailed claim-by-claim verification
        improvement_summary: How Round 2 improved over Round 1
        evidence_summary: Summary of grounded evidence
        sources_used: All evidence sources
        agent_outputs: All individual agent responses (legacy)
        reasoning_trace: Complete reasoning trace
        memory_hits: Similar past queries found
        confidence_breakdown: Mathematical breakdown
    """
    query: str = Field(..., description="Original user query")
    final_answer: str = Field(..., description="Final synthesized answer")
    confidence_score: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="COMPUTED confidence score (not LLM generated)"
    )
    confidence_level: str = Field(
        default="medium",
        description="Human-readable confidence level (very-low to very-high)"
    )
    confidence_reason: str = Field(
        default="",
        description="Explanation of how confidence was calculated"
    )
    
    # Phase 4: Multi-round outputs
    round_1_output: Optional[RoundOutput] = Field(
        None,
        description="Round 1 agent outputs (initial)"
    )
    round_2_output: Optional[RoundOutput] = Field(
        None,
        description="Round 2 agent outputs (refined)"
    )
    
    # Phase 4: Claim-level analysis
    claims_analysis: List[ClaimAnalysis] = Field(
        default_factory=list,
        description="Claim-by-claim verification results"
    )
    
    # Phase 4: Improvement tracking
    improvement_summary: Optional[ImprovementSummary] = Field(
        None,
        description="Summary of improvement from Round 1 to Round 2"
    )
    
    # Evidence and sources
    evidence_summary: Optional[EvidenceSummary] = Field(
        None,
        description="Summary of grounded evidence from retrieval"
    )
    sources_used: List[str] = Field(
        default_factory=list,
        description="All evidence sources referenced"
    )
    
    # Legacy fields (backward compatibility)
    agent_outputs: List[AgentResponse] = Field(
        default_factory=list,
        description="All agent responses for transparency"
    )
    reasoning_trace: Optional[str] = Field(
        None, 
        description="Complete reasoning trace"
    )
    memory_hits: int = Field(
        default=0,
        description="Number of similar past queries found"
    )
    confidence_breakdown: Optional[ConfidenceBreakdown] = Field(
        None,
        description="Mathematical breakdown of confidence calculation"
    )
