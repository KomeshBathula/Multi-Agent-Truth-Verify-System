"""
Data models and schemas for the Multi-Agent Truth Verifier system.

This module defines all Pydantic models used for:
- API request/response validation
- Agent input/output structure
- Inter-agent communication
- Evidence and confidence tracking (Phase 3)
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


class EvidenceSummary(BaseModel):
    """
    Schema for evidence summary from grounded retrieval (Phase 3).
    
    Attributes:
        supported_claims: Claims with evidence support
        unsupported_claims: Claims lacking evidence
        conflicting_claims: Claims with contradictory evidence
        sources_used: List of sources referenced
        evidence_count: Number of evidence pieces retrieved
    """
    supported_claims: List[str] = Field(default_factory=list)
    unsupported_claims: List[str] = Field(default_factory=list)
    conflicting_claims: List[str] = Field(default_factory=list)
    sources_used: List[str] = Field(default_factory=list)
    evidence_count: int = Field(default=0)
    knowledge_gaps: Optional[str] = Field(None)


class ConfidenceBreakdown(BaseModel):
    """
    Schema for computed confidence breakdown (Phase 3).
    
    Shows exactly how confidence was calculated mathematically.
    """
    evidence_contribution: float = Field(default=0.0)
    critic_penalty: float = Field(default=0.0)
    agreement_bonus: float = Field(default=0.0)
    other_factors: Dict[str, float] = Field(default_factory=dict)


class FinalResponse(BaseModel):
    """
    Schema for the final aggregated response from all agents.
    
    Enhanced for Phase 3 with evidence grounding and computed confidence.
    
    Attributes:
        query: The original user query
        final_answer: The synthesized final answer from the Judge agent
        confidence_score: COMPUTED confidence level (0.0 to 1.0) - NOT LLM generated
        confidence_level: Human-readable confidence level
        confidence_reason: Explanation of confidence calculation
        evidence_summary: Summary of grounded evidence used
        sources_used: List of all evidence sources
        agent_outputs: List of all individual agent responses for transparency
        reasoning_trace: Complete reasoning trace across all agents
        memory_hits: Similar past queries found (for learning)
        confidence_breakdown: Mathematical breakdown of confidence score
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
    evidence_summary: Optional[EvidenceSummary] = Field(
        None,
        description="Summary of grounded evidence from retrieval"
    )
    sources_used: List[str] = Field(
        default_factory=list,
        description="All evidence sources referenced"
    )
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
