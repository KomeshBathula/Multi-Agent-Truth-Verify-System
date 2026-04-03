"""
Evidence Agent for the Multi-Agent Truth Verifier system.

The Evidence Agent validates claims made by the Generator and identified
by the Critic. It searches for supporting or contradicting evidence using
REAL external data sources (retrieval service).

Role: Validate claims with GROUNDED evidence, NO hallucination
"""

from typing import Any, Dict, Optional, List
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse
from app.services.retrieval_service import get_retrieval_service, Evidence


class EvidenceAgent(BaseAgent):
    """
    Evidence Agent - Validates claims with GROUNDED evidence from retrieval.
    
    CRITICAL: This agent uses REAL data from retrieval service.
    It does NOT hallucinate evidence. If evidence is insufficient, it says so.
    
    Key characteristics:
    - Objective and data-driven
    - Retrieves REAL evidence from knowledge base or web
    - Validates claims from BOTH Generator AND Critic against retrieved data
    - NEVER invents or hallucinates evidence
    - Reports "INSUFFICIENT EVIDENCE" when data is lacking
    - Structured output: supported/unsupported/conflicting claims + sources
    """
    
    def __init__(self):
        """Initialize the Evidence Agent."""
        super().__init__(agent_name="evidence")
        self.retrieval_service = get_retrieval_service()
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the evidence validation prompt with REAL retrieved evidence.
        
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
        
        # CRITICAL: Retrieve REAL evidence from external sources
        retrieved_evidence: List[Evidence] = self.retrieval_service.retrieve(query, max_results=5)
        
        # Format retrieved evidence for prompt
        evidence_context = self._format_evidence(retrieved_evidence)
        
        system_prompt = """You are the EVIDENCE agent in a multi-agent truth verification system.

Your role is to VALIDATE CLAIMS using GROUNDED EVIDENCE from the retrieval system.

CRITICAL INSTRUCTIONS:
1. You MUST base your analysis on the RETRIEVED EVIDENCE provided below
2. DO NOT hallucinate or invent evidence - if it's not in the retrieved documents, say "INSUFFICIENT EVIDENCE"
3. Evaluate claims from BOTH the Generator AND the Critic against retrieved evidence
4. Be OBJECTIVE - cite specific sources when supporting or refuting claims
5. Distinguish between:
   - WELL-SUPPORTED: Direct evidence from retrieved sources
   - PARTIALLY-SUPPORTED: Some evidence exists but incomplete
   - UNSUPPORTED: No evidence found in retrieved documents
   - CONTRADICTED: Retrieved evidence directly contradicts the claim

OUTPUT FORMAT (STRICT):
You MUST output your analysis in this EXACT structure:

SUPPORTED_CLAIMS:
- [Claim text] | Source: [source name]

UNSUPPORTED_CLAIMS:
- [Claim text] | Reason: [Why no evidence found]

CONFLICTING_CLAIMS:
- [Claim text] | Conflict: [What contradicts it] | Source: [source name]

EVIDENCE_SUMMARY:
[Brief 2-3 sentence summary of what the evidence shows]

SOURCES_USED:
- [Source 1 name]
- [Source 2 name]
- [etc.]

KNOWLEDGE_GAPS:
[What could not be validated due to insufficient evidence]

IMPORTANT: Only use information from the RETRIEVED EVIDENCE section. Do NOT use your general knowledge."""
        
        user_prompt = f"""Original Question: {query}

=== RETRIEVED EVIDENCE ===
{evidence_context}

=== GENERATOR'S POSITION ===
Answer: {generator_output}
Reasoning: {generator_reasoning}

=== CRITIC'S POSITION ===
Critique: {critic_output}
Full Analysis: {critic_reasoning[:500]}...

Now validate the claims and critiques using ONLY the RETRIEVED EVIDENCE above.
If evidence is insufficient, explicitly state "INSUFFICIENT EVIDENCE" for those claims."""
        
        # Store retrieved evidence in input_data for later use
        input_data["retrieved_evidence"] = retrieved_evidence
        
        return user_prompt, system_prompt
    
    def _format_evidence(self, evidence_list: List[Evidence]) -> str:
        """
        Format retrieved evidence for prompt inclusion.
        
        Args:
            evidence_list: List of Evidence objects
        
        Returns:
            str: Formatted evidence text
        """
        if not evidence_list:
            return "NO EVIDENCE RETRIEVED - Insufficient data available."
        
        formatted = []
        for i, evidence in enumerate(evidence_list, 1):
            formatted.append(f"""
[EVIDENCE {i}]
Title: {evidence.title}
Source: {evidence.source}
Relevance Score: {evidence.relevance_score:.2f}
Content:
{evidence.content}
---
""")
        
        return "\n".join(formatted)
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the evidence analysis into a structured AgentResponse.
        
        Args:
            raw_response: Raw LLM evidence analysis (structured format)
            input_data: Original input data (includes retrieved_evidence)
        
        Returns:
            AgentResponse: Structured evidence report with sources
        """
        # Extract structured sections
        supported_claims = self._extract_section(raw_response, "SUPPORTED_CLAIMS:")
        unsupported_claims = self._extract_section(raw_response, "UNSUPPORTED_CLAIMS:")
        conflicting_claims = self._extract_section(raw_response, "CONFLICTING_CLAIMS:")
        evidence_summary = self._extract_section(raw_response, "EVIDENCE_SUMMARY:")
        sources_used = self._extract_section(raw_response, "SOURCES_USED:")
        knowledge_gaps = self._extract_section(raw_response, "KNOWLEDGE_GAPS:")
        
        # Count claim types (for backwards compatibility with pipeline)
        supported_count = len([line for line in supported_claims.split('\n') if line.strip().startswith('-')])
        unsupported_count = len([line for line in unsupported_claims.split('\n') if line.strip().startswith('-')])
        conflicting_count = len([line for line in conflicting_claims.split('\n') if line.strip().startswith('-')])
        
        # Extract sources list
        sources_list = [line.strip('- ').strip() for line in sources_used.split('\n') if line.strip().startswith('-')]
        
        # Get retrieved evidence metadata
        retrieved_evidence = input_data.get("retrieved_evidence", [])
        
        return AgentResponse(
            agent=self.agent_name,
            output=evidence_summary.strip() if evidence_summary else raw_response[:300],
            reasoning=raw_response,  # Full structured analysis
            metadata={
                "query": input_data.get("query", ""),
                # New structured format
                "supported_claims": supported_claims.strip(),
                "unsupported_claims": unsupported_claims.strip(),
                "conflicting_claims": conflicting_claims.strip(),
                "evidence_summary": evidence_summary.strip(),
                "sources_used": sources_list,
                "knowledge_gaps": knowledge_gaps.strip(),
                # Counts (for confidence computation)
                "supported_count": supported_count,
                "unsupported_count": unsupported_count,
                "conflicting_count": conflicting_count,
                # Retrieved evidence metadata
                "retrieved_evidence_count": len(retrieved_evidence),
                "retrieved_sources": [e.source for e in retrieved_evidence],
                # Full analysis
                "full_analysis": raw_response,
                "agent_type": "evidence_grounded"
            }
        )
    
    def _extract_section(self, text: str, header: str) -> str:
        """
        Extract a section from structured output.
        
        Args:
            text: Full response text
            header: Section header to find
        
        Returns:
            str: Extracted section content
        """
        if header not in text:
            return ""
        
        parts = text.split(header)
        if len(parts) < 2:
            return ""
        
        # Get text after header until next section or end
        section_text = parts[1]
        
        # Find next section header (all caps followed by colon)
        next_headers = ["SUPPORTED_CLAIMS:", "UNSUPPORTED_CLAIMS:", "CONFLICTING_CLAIMS:", 
                       "EVIDENCE_SUMMARY:", "SOURCES_USED:", "KNOWLEDGE_GAPS:"]
        
        min_index = len(section_text)
        for next_header in next_headers:
            if next_header != header and next_header in section_text:
                idx = section_text.index(next_header)
                min_index = min(min_index, idx)
        
        return section_text[:min_index].strip()
    
    def get_temperature(self) -> float:
        """Evidence agent uses lower temperature for factual analysis."""
        return 0.3
