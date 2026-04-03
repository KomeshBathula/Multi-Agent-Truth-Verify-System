"""
Data models and schemas for the Multi-Agent Truth Verifier system.

This module defines all Pydantic models used for:
- API request/response validation
- Agent input/output structure
- Inter-agent communication
"""

from typing import List, Optional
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


class FinalResponse(BaseModel):
    """
    Schema for the final aggregated response from all agents.
    
    Attributes:
        query: The original user query
        final_answer: The synthesized final answer from the Judge agent
        confidence_score: Confidence level (0.0 to 1.0)
        agent_outputs: List of all individual agent responses for transparency
        reasoning_trace: Complete reasoning trace across all agents
    """
    query: str = Field(..., description="Original user query")
    final_answer: str = Field(..., description="Final synthesized answer")
    confidence_score: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Confidence score between 0 and 1"
    )
    agent_outputs: List[AgentResponse] = Field(
        default_factory=list,
        description="All agent responses for transparency"
    )
    reasoning_trace: Optional[str] = Field(
        None, 
        description="Complete reasoning trace"
    )
