"""
Evidence Agent for the Multi-Agent Truth Verifier system.

Phase 4 Enhancement: Claim-level evidence verification.
Each claim is now verified individually with status tracking.

Role: Validate claims with GROUNDED evidence, NO hallucination
"""

from typing import Any, Dict, Optional, List
from dataclasses import dataclass
from enum import Enum
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse
from app.services.retrieval_service import get_retrieval_service, Evidence
from app.services.claim_extractor import extract_claims, ExtractedClaim, ClaimImportance


class ClaimStatus(str, Enum):
    """Status of a claim after evidence verification."""
    SUPPORTED = "SUPPORTED"           # Evidence supports the claim
    UNSUPPORTED = "UNSUPPORTED"       # No evidence found
    CONFLICTING = "CONFLICTING"       # Evidence contradicts the claim
    INSUFFICIENT = "INSUFFICIENT"     # Not enough evidence to determine
    PARTIALLY_SUPPORTED = "PARTIALLY_SUPPORTED"  # Some evidence, not conclusive


@dataclass
class ClaimAnalysis:
    """
    Analysis result for a single claim.
    
    Attributes:
        claim: The original claim text
        status: Verification status
        importance: How critical this claim is
        evidence: Supporting/contradicting evidence text
        sources: Sources used for verification
        confidence: Confidence in this specific claim (0-1)
    """
    claim: str
    status: ClaimStatus
    importance: ClaimImportance
    evidence: str
    sources: List[str]
    confidence: float
    
    def to_dict(self) -> dict:
        return {
            "claim": self.claim,
            "status": self.status.value,
            "importance": self.importance.value,
            "evidence": self.evidence,
            "sources": self.sources,
            "confidence": self.confidence
        }


class EvidenceAgent(BaseAgent):
    """
    Evidence Agent - Validates claims with GROUNDED evidence from retrieval.
    
    Phase 4 Enhancement:
    - Extracts individual claims from generator output
    - Verifies EACH claim separately
    - Tracks per-claim status and confidence
    - Provides structured claim analysis output
    
    CRITICAL: This agent uses REAL data from retrieval service.
    It does NOT hallucinate evidence. If evidence is insufficient, it says so.
    """
    
    def __init__(self):
        """Initialize the Evidence Agent."""
        super().__init__(agent_name="evidence")
        self.retrieval_service = get_retrieval_service()
    
    def run(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Execute claim-level evidence verification.
        
        Overrides base run() to implement claim-level analysis.
        
        Args:
            input_data: Dictionary containing query and generator/critic outputs
        
        Returns:
            AgentResponse: Structured evidence report with claim analysis
        """
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"[{self.agent_name.upper()}] Starting claim-level evidence verification")
        
        query = input_data.get("query", "")
        generator_output = input_data.get("generator_output", "")
        generator_reasoning = input_data.get("generator_reasoning", "")
        
        # STEP 1: Extract claims from generator output
        claims = extract_claims(generator_output + " " + generator_reasoning, use_llm=True)
        logger.info(f"Extracted {len(claims)} claims for verification")
        
        # STEP 2: Retrieve evidence for the overall query
        all_evidence = self.retrieval_service.retrieve(query, max_results=7)
        
        # STEP 3: Verify each claim individually
        claims_analysis = []
        for claim in claims:
            analysis = self._verify_claim(claim, all_evidence, query)
            claims_analysis.append(analysis)
        
        # STEP 4: Build structured output
        return self._build_response(input_data, claims_analysis, all_evidence)
    
    def _verify_claim(
        self, 
        claim: ExtractedClaim, 
        evidence_pool: List[Evidence],
        query: str
    ) -> ClaimAnalysis:
        """
        Verify a single claim against the evidence pool.
        
        Args:
            claim: The claim to verify
            evidence_pool: Available evidence pieces
            query: Original query for context
        
        Returns:
            ClaimAnalysis: Verification result for this claim
        """
        # Find relevant evidence for this specific claim
        relevant_evidence = self._find_relevant_evidence(claim.text, evidence_pool)
        
        if not relevant_evidence:
            # No evidence found - mark as INSUFFICIENT (not UNSUPPORTED)
            return ClaimAnalysis(
                claim=claim.text,
                status=ClaimStatus.INSUFFICIENT,
                importance=claim.importance,
                evidence="No directly relevant evidence found in knowledge base.",
                sources=[],
                confidence=0.5  # Neutral - absence of evidence is not evidence of absence
            )
        
        # Use LLM to analyze evidence relevance to claim
        analysis_result = self._analyze_claim_evidence(claim, relevant_evidence)
        
        return analysis_result
    
    def _find_relevant_evidence(
        self, 
        claim_text: str, 
        evidence_pool: List[Evidence]
    ) -> List[Evidence]:
        """
        Find evidence pieces relevant to a specific claim.
        
        Uses keyword matching and relevance scores.
        
        Args:
            claim_text: The claim text
            evidence_pool: All available evidence
        
        Returns:
            List[Evidence]: Relevant evidence pieces
        """
        # Extract key terms from claim
        claim_lower = claim_text.lower()
        claim_words = set(claim_lower.split())
        
        # Filter to evidence with keyword overlap or high relevance
        relevant = []
        for evidence in evidence_pool:
            content_lower = evidence.content.lower()
            title_lower = evidence.title.lower()
            
            # Check for word overlap
            overlap = sum(1 for word in claim_words if word in content_lower or word in title_lower)
            
            # Include if good overlap or high relevance score
            if overlap >= 2 or evidence.relevance_score >= 0.5:
                relevant.append(evidence)
        
        return relevant
    
    def _analyze_claim_evidence(
        self, 
        claim: ExtractedClaim, 
        evidence: List[Evidence]
    ) -> ClaimAnalysis:
        """
        Use LLM to analyze claim against evidence.
        
        Args:
            claim: The claim to analyze
            evidence: Relevant evidence pieces
        
        Returns:
            ClaimAnalysis: Analysis result
        """
        # Format evidence for prompt
        evidence_text = "\n".join([
            f"[{e.source}]: {e.content[:500]}" for e in evidence
        ])
        sources = [e.source for e in evidence]
        
        system_prompt = """You are an evidence analyzer. Determine if the claim is supported by the evidence.

RESPOND IN THIS EXACT FORMAT:
STATUS: [SUPPORTED/UNSUPPORTED/CONFLICTING/INSUFFICIENT/PARTIALLY_SUPPORTED]
CONFIDENCE: [0.0 to 1.0]
EXPLANATION: [Brief explanation]

Rules:
- SUPPORTED: Clear evidence supports the claim
- UNSUPPORTED: Evidence contradicts or no support
- CONFLICTING: Evidence is mixed/contradictory
- INSUFFICIENT: Not enough evidence to judge
- PARTIALLY_SUPPORTED: Some evidence, but not conclusive

Be OBJECTIVE. Only use the provided evidence."""

        user_prompt = f"""CLAIM: {claim.text}

EVIDENCE:
{evidence_text}

Analyze whether the evidence supports, refutes, or is insufficient for this claim."""

        try:
            response = self.llm_service.call_llm(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.2,
                max_tokens=300
            )
            
            # Parse response
            status = self._parse_status(response)
            confidence = self._parse_confidence(response)
            explanation = self._parse_explanation(response)
            
            return ClaimAnalysis(
                claim=claim.text,
                status=status,
                importance=claim.importance,
                evidence=explanation,
                sources=sources,
                confidence=confidence
            )
            
        except Exception as e:
            # Fallback
            return ClaimAnalysis(
                claim=claim.text,
                status=ClaimStatus.INSUFFICIENT,
                importance=claim.importance,
                evidence=f"Analysis failed: {str(e)}",
                sources=sources,
                confidence=0.5
            )
    
    def _parse_status(self, response: str) -> ClaimStatus:
        """Parse status from LLM response."""
        response_upper = response.upper()
        if "STATUS: SUPPORTED" in response_upper or "STATUS:SUPPORTED" in response_upper:
            return ClaimStatus.SUPPORTED
        elif "STATUS: CONFLICTING" in response_upper:
            return ClaimStatus.CONFLICTING
        elif "STATUS: PARTIALLY" in response_upper:
            return ClaimStatus.PARTIALLY_SUPPORTED
        elif "STATUS: UNSUPPORTED" in response_upper:
            return ClaimStatus.UNSUPPORTED
        else:
            return ClaimStatus.INSUFFICIENT
    
    def _parse_confidence(self, response: str) -> float:
        """Parse confidence from LLM response."""
        import re
        match = re.search(r'CONFIDENCE:\s*([\d.]+)', response, re.IGNORECASE)
        if match:
            try:
                conf = float(match.group(1))
                return max(0.0, min(1.0, conf))
            except ValueError:
                pass
        return 0.5
    
    def _parse_explanation(self, response: str) -> str:
        """Parse explanation from LLM response."""
        if "EXPLANATION:" in response.upper():
            parts = response.upper().split("EXPLANATION:")
            if len(parts) > 1:
                return parts[1].strip()[:300]
        return response[:300]
    
    def _build_response(
        self, 
        input_data: Dict[str, Any],
        claims_analysis: List[ClaimAnalysis],
        all_evidence: List[Evidence]
    ) -> AgentResponse:
        """
        Build the final AgentResponse with claim analysis.
        
        Args:
            input_data: Original input data
            claims_analysis: List of claim analysis results
            all_evidence: All retrieved evidence
        
        Returns:
            AgentResponse: Structured response
        """
        # Count by status
        status_counts = {status: 0 for status in ClaimStatus}
        for analysis in claims_analysis:
            status_counts[analysis.status] += 1
        
        # Build summary
        supported = [a for a in claims_analysis if a.status == ClaimStatus.SUPPORTED]
        unsupported = [a for a in claims_analysis if a.status == ClaimStatus.UNSUPPORTED]
        conflicting = [a for a in claims_analysis if a.status == ClaimStatus.CONFLICTING]
        insufficient = [a for a in claims_analysis if a.status == ClaimStatus.INSUFFICIENT]
        partial = [a for a in claims_analysis if a.status == ClaimStatus.PARTIALLY_SUPPORTED]
        
        # Calculate overall evidence quality
        total_claims = len(claims_analysis)
        supported_ratio = len(supported) / total_claims if total_claims > 0 else 0
        
        # Build output text
        output_text = self._format_summary(claims_analysis, supported_ratio)
        
        # Build full reasoning
        reasoning = self._format_full_analysis(claims_analysis)
        
        # Collect all sources
        all_sources = list(set([
            source for a in claims_analysis for source in a.sources
        ]))
        
        return AgentResponse(
            agent=self.agent_name,
            output=output_text,
            reasoning=reasoning,
            metadata={
                "query": input_data.get("query", ""),
                # Claim-level analysis (Phase 4)
                "claims_analysis": [a.to_dict() for a in claims_analysis],
                "total_claims": total_claims,
                # Status counts
                "supported_count": len(supported),
                "unsupported_count": len(unsupported),
                "conflicting_count": len(conflicting),
                "insufficient_count": len(insufficient),
                "partial_count": len(partial),
                # Legacy fields (backward compatibility)
                "supported_claims": "\n".join([a.claim for a in supported]),
                "unsupported_claims": "\n".join([a.claim for a in unsupported]),
                "conflicting_claims": "\n".join([a.claim for a in conflicting]),
                # Sources
                "sources_used": all_sources,
                "retrieved_evidence_count": len(all_evidence),
                # Quality metrics
                "supported_ratio": supported_ratio,
                "evidence_quality": "good" if supported_ratio >= 0.5 else "weak",
                "knowledge_gaps": f"{len(insufficient)} claims have insufficient evidence",
                "agent_type": "evidence_claim_level"
            }
        )
    
    def _format_summary(self, claims_analysis: List[ClaimAnalysis], supported_ratio: float) -> str:
        """Format a summary of the claim analysis."""
        total = len(claims_analysis)
        supported = sum(1 for a in claims_analysis if a.status == ClaimStatus.SUPPORTED)
        unsupported = sum(1 for a in claims_analysis if a.status == ClaimStatus.UNSUPPORTED)
        insufficient = sum(1 for a in claims_analysis if a.status == ClaimStatus.INSUFFICIENT)
        
        quality = "strong" if supported_ratio >= 0.6 else "moderate" if supported_ratio >= 0.3 else "weak"
        
        return (
            f"Analyzed {total} claims. "
            f"Evidence support is {quality}: "
            f"{supported} supported, {unsupported} unsupported, {insufficient} insufficient evidence. "
            f"Support ratio: {supported_ratio:.0%}"
        )
    
    def _format_full_analysis(self, claims_analysis: List[ClaimAnalysis]) -> str:
        """Format the full claim-by-claim analysis."""
        lines = ["CLAIM-LEVEL ANALYSIS:", ""]
        
        for i, analysis in enumerate(claims_analysis, 1):
            lines.append(f"CLAIM {i}: {analysis.claim}")
            lines.append(f"  Status: {analysis.status.value}")
            lines.append(f"  Importance: {analysis.importance.value}")
            lines.append(f"  Confidence: {analysis.confidence:.2f}")
            lines.append(f"  Evidence: {analysis.evidence[:200]}")
            lines.append(f"  Sources: {', '.join(analysis.sources) if analysis.sources else 'None'}")
            lines.append("")
        
        return "\n".join(lines)
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """Legacy method - not used in claim-level mode."""
        return "", ""
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """Legacy method - not used in claim-level mode."""
        return AgentResponse(agent=self.agent_name, output="", reasoning="")
    
    def get_temperature(self) -> float:
        """Evidence agent uses lower temperature for factual analysis."""
        return 0.3
