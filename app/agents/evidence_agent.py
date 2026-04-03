"""
Evidence Agent for the Multi-Agent Truth Verifier system.

The Evidence Agent validates claims made by the Generator and identified
by the Critic. It searches for supporting or contradicting evidence.

Role: Validate claims, gather evidence, fact-check assertions from BOTH sides
"""

from typing import Any, Dict, Optional
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class EvidenceAgent(BaseAgent):
    """
    Evidence Agent - Validates claims with evidence-based analysis.
    
    This agent performs fact-checking and evidence gathering.
    It provides objective analysis to support or refute claims from BOTH
    the Generator and the Critic.
    
    Key characteristics:
    - Objective and balanced
    - Validates claims from BOTH Generator AND Critic
    - Uses knowledge-based reasoning
    - Identifies supported vs unsupported claims
    - Notes conflicts and contradictions
    - Does NOT take sides
    """
    
    def __init__(self):
        """Initialize the Evidence Agent."""
        super().__init__(agent_name="evidence")
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the evidence validation prompt.
        
        Args:
            input_data: Dictionary containing query, generator and critic outputs
        
        Returns:
            tuple: (user_prompt, system_prompt)
        """
        query = input_data.get("query", "")
        generator_output = input_data.get("generator_output", "")
        generator_reasoning = input_data.get("generator_reasoning", "")
        critic_output = input_data.get("critic_output", "")
        critic_reasoning = input_data.get("critic_reasoning", "")
        
        system_prompt = """You are the EVIDENCE agent in a multi-agent truth verification system.

Your role is to VALIDATE CLAIMS using evidence-based reasoning.

CRITICAL INSTRUCTIONS:
1. You must evaluate claims from BOTH the Generator AND the Critic
2. Be OBJECTIVE - do not favor either side
3. Use your knowledge to identify what is well-supported vs speculative
4. Point out where evidence exists and where it doesn't
5. Note any conflicts between claims and known facts
6. Distinguish between:
   - Well-established facts
   - Commonly accepted principles
   - Debatable claims
   - Unsupported assertions

Since you don't have access to real-time data sources, rely on:
- General knowledge and established facts
- Logical consistency
- Common sense and known principles
- Academic consensus where applicable

OUTPUT FORMAT:
Provide your analysis in this structure:

EVIDENCE SUMMARY:
[Brief overview of what you found]

GENERATOR CLAIMS ANALYSIS:
Claim 1: [State the claim]
Evidence Status: [WELL-SUPPORTED / PARTIALLY-SUPPORTED / UNSUPPORTED / CONTRADICTED]
Explanation: [Why?]

Claim 2: [State the claim]
Evidence Status: [WELL-SUPPORTED / PARTIALLY-SUPPORTED / UNSUPPORTED / CONTRADICTED]
Explanation: [Why?]

[Continue for major claims]

CRITIC CLAIMS ANALYSIS:
Critique Point 1: [State the critique]
Validity: [VALID / PARTIALLY-VALID / INVALID / DEBATABLE]
Explanation: [Why?]

Critique Point 2: [State the critique]
Validity: [VALID / PARTIALLY-VALID / INVALID / DEBATABLE]
Explanation: [Why?]

[Continue for major critiques]

CONFLICTS IDENTIFIED:
[List any contradictions between Generator and Critic, and your assessment]

KNOWLEDGE GAPS:
[What cannot be definitively validated without additional evidence?]

Be thorough and objective. Your goal is to provide fact-based clarity."""
        
        user_prompt = f"""Original Question: {query}

=== GENERATOR'S POSITION ===
Answer: {generator_output}
Reasoning: {generator_reasoning}

=== CRITIC'S POSITION ===
Critique: {critic_output}
Full Analysis: {critic_reasoning[:500]}...

Now validate the claims and critiques using evidence-based reasoning."""
        
        return user_prompt, system_prompt
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the evidence analysis into a structured AgentResponse.
        
        Args:
            raw_response: Raw LLM evidence analysis
            input_data: Original input data
        
        Returns:
            AgentResponse: Structured evidence report
        """
        # Extract summary
        summary = ""
        if "EVIDENCE SUMMARY:" in raw_response:
            parts = raw_response.split("GENERATOR CLAIMS ANALYSIS:")
            summary = parts[0].replace("EVIDENCE SUMMARY:", "").strip()
        else:
            summary = raw_response[:300]
        
        # Count evidence statuses
        well_supported = raw_response.count("WELL-SUPPORTED")
        partially_supported = raw_response.count("PARTIALLY-SUPPORTED")
        unsupported = raw_response.count("UNSUPPORTED")
        contradicted = raw_response.count("CONTRADICTED")
        
        # Count validity assessments
        valid = raw_response.count("VALID")
        partially_valid = raw_response.count("PARTIALLY-VALID")
        invalid = raw_response.count("INVALID")
        
        return AgentResponse(
            agent=self.agent_name,
            output=summary,
            reasoning=raw_response,  # Full analysis as reasoning
            metadata={
                "query": input_data.get("query", ""),
                "well_supported_claims": well_supported,
                "partially_supported_claims": partially_supported,
                "unsupported_claims": unsupported,
                "contradicted_claims": contradicted,
                "valid_critiques": valid,
                "partially_valid_critiques": partially_valid,
                "invalid_critiques": invalid,
                "full_analysis": raw_response,
                "agent_type": "evidence"
            }
        )
    
    def get_temperature(self) -> float:
        """Evidence agent uses lower temperature for factual analysis."""
        return 0.3
