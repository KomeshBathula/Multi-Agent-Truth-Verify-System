"""
Judge Agent for the Multi-Agent Truth Verifier system.

Phase 4 Enhancement: Round comparison and improvement assessment.

The Judge Agent synthesizes all previous agent outputs into a final,
balanced response with a confidence score. Now compares Round 1 vs Round 2.

Role: Synthesize all inputs, make final decision, evaluate improvement
MUST NOT blindly trust Generator - MUST consider Critic seriously
"""

from typing import Any, Dict, Optional
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class JudgeAgent(BaseAgent):
    """
    Judge Agent - Synthesizes final answer from all agent outputs.
    
    Phase 4 Enhancement:
    - Compares Round 1 vs Round 2 answers
    - Evaluates improvement quality
    - Penalizes unresolved flaws
    - Uses claim-level evidence analysis
    
    CRITICAL RULES:
    - MUST NOT blindly trust the Generator
    - MUST seriously consider the Critic's points
    - MUST weigh Evidence objectively
    - MUST evaluate Round 1 vs Round 2 improvement
    - MUST provide honest confidence scores
    - MUST acknowledge when answer is uncertain
    """
    
    def __init__(self):
        """Initialize the Judge Agent."""
        super().__init__(agent_name="judge")
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the synthesis and judgment prompt.
        
        Phase 4: Now includes round comparison.
        
        Args:
            input_data: Dictionary containing all agent outputs from both rounds
        
        Returns:
            tuple: (user_prompt, system_prompt)
        """
        query = input_data.get("query", "")
        
        # Round 1 data
        round1_answer = input_data.get("round1_answer", "")
        round1_critique = input_data.get("round1_critique", "")
        round1_evidence = input_data.get("round1_evidence", "")
        
        # Round 2 data
        round2_answer = input_data.get("round2_answer", "")
        round2_critique = input_data.get("round2_critique", "")
        round2_evidence = input_data.get("round2_evidence", "")
        
        # Computed confidence (from confidence service)
        computed_confidence = input_data.get("computed_confidence", 0.5)
        confidence_reason = input_data.get("confidence_reason", "")
        
        # Claim analysis
        claims_analysis = input_data.get("claims_analysis", [])
        
        # Improvement signals
        improvement_assessment = input_data.get("improvement_assessment", "UNKNOWN")
        flaws_resolved = input_data.get("flaws_resolved", 0)
        flaws_unresolved = input_data.get("flaws_unresolved", 0)
        
        system_prompt = """You are the JUDGE agent in a multi-agent truth verification system.

This is the FINAL JUDGMENT phase after TWO rounds of debate.

Your role is to:
1. COMPARE Round 1 vs Round 2 answers
2. EVALUATE the improvement (or lack thereof)
3. SYNTHESIZE the BEST final answer
4. Use the COMPUTED confidence score (provided below)

🚨 CRITICAL RULES:
1. DO NOT blindly accept either Round's answer
2. SERIOUSLY CONSIDER the Critic's unresolved flaws
3. WEIGH the claim-level evidence objectively
4. If Round 2 didn't improve much, SAY SO
5. Penalize unresolved flaws in your assessment
6. The confidence score is COMPUTED mathematically - TRUST IT
7. Be intellectually honest - if uncertain, admit it

OUTPUT FORMAT:
Provide your final judgment in this structure:

ROUND COMPARISON:
[How does Round 2 compare to Round 1? What improved? What didn't?]

FINAL ANSWER:
[Your synthesized, balanced answer - taking the BEST from both rounds]

QUALITY ASSESSMENT:
- Round 1 Quality: [POOR/FAIR/GOOD/EXCELLENT]
- Round 2 Quality: [POOR/FAIR/GOOD/EXCELLENT]
- Improvement: [SIGNIFICANT/SOME/NONE/REGRESSION]
- Flaws Resolved: [X of Y]

EVIDENCE VERDICT:
[What did the claim-level evidence show? How many claims were supported?]

UNRESOLVED ISSUES:
[What problems still remain after both rounds?]

CONFIDENCE ASSESSMENT:
[Explain why the computed confidence score is appropriate]

FINAL VERDICT:
[Is this answer trustworthy? What caveats apply?]

Be thorough, balanced, and intellectually honest. This is the FINAL WORD."""

        # Format claims analysis
        claims_text = ""
        if claims_analysis:
            claims_text = "\n".join([
                f"- {c.get('claim', '')[:80]}: {c.get('status', 'UNKNOWN')}"
                for c in claims_analysis[:5]
            ])
        
        user_prompt = f"""Original Question: {query}

=== ROUND 1 ===
Generator Answer:
{round1_answer[:600]}

Critic Feedback:
{round1_critique[:400]}

Evidence Summary:
{round1_evidence[:400]}

=== ROUND 2 (REFINED) ===
Generator Answer:
{round2_answer[:600]}

Critic Assessment:
{round2_critique[:400]}

Evidence Summary:
{round2_evidence[:400]}

=== CLAIM-LEVEL EVIDENCE ===
{claims_text if claims_text else "No claim-level analysis available"}

=== COMPUTED METRICS ===
Confidence Score: {computed_confidence:.2f}
Confidence Reason: {confidence_reason}
Improvement Assessment: {improvement_assessment}
Flaws Resolved: {flaws_resolved}
Flaws Unresolved: {flaws_unresolved}

Now provide your FINAL JUDGMENT comparing both rounds and synthesizing the best answer."""

        return user_prompt, system_prompt
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the judgment into a structured AgentResponse.
        
        Phase 4: Includes round comparison metadata.
        """
        # Extract final answer
        final_answer = ""
        if "FINAL ANSWER:" in raw_response:
            parts = raw_response.split("QUALITY ASSESSMENT:")
            final_answer = parts[0].split("FINAL ANSWER:")[1].strip() if "FINAL ANSWER:" in parts[0] else ""
        
        if not final_answer:
            # Try alternative extraction
            for section in ["FINAL ANSWER:", "FINAL VERDICT:"]:
                if section in raw_response:
                    idx = raw_response.index(section) + len(section)
                    end_idx = idx + 500
                    final_answer = raw_response[idx:end_idx].split("\n\n")[0].strip()
                    break
        
        if not final_answer:
            final_answer = raw_response[:400]
        
        # Extract quality assessments
        round1_quality = self._extract_quality(raw_response, "Round 1 Quality:")
        round2_quality = self._extract_quality(raw_response, "Round 2 Quality:")
        improvement = self._extract_quality(raw_response, "Improvement:")
        
        # Get computed confidence from input
        computed_confidence = input_data.get("computed_confidence", 0.5)
        
        # Determine if there was actual improvement
        improvement_score = {
            "SIGNIFICANT": 1.0,
            "SOME": 0.5,
            "NONE": 0.0,
            "REGRESSION": -0.5
        }.get(improvement.upper(), 0.0)
        
        return AgentResponse(
            agent=self.agent_name,
            output=final_answer,
            reasoning=raw_response,
            metadata={
                "query": input_data.get("query", ""),
                "confidence_score": computed_confidence,
                "round1_quality": round1_quality,
                "round2_quality": round2_quality,
                "improvement": improvement,
                "improvement_score": improvement_score,
                "flaws_resolved": input_data.get("flaws_resolved", 0),
                "flaws_unresolved": input_data.get("flaws_unresolved", 0),
                "full_judgment": raw_response,
                "agent_type": "judge_multiround"
            }
        )
    
    def _extract_quality(self, response: str, marker: str) -> str:
        """Extract a quality assessment value from response."""
        if marker in response:
            idx = response.index(marker) + len(marker)
            # Get the word after the marker
            remaining = response[idx:idx+50].strip()
            # Extract first word/value
            value = remaining.split()[0] if remaining.split() else "UNKNOWN"
            return value.strip('[]():,')
        return "UNKNOWN"
    
    def get_temperature(self) -> float:
        """Judge uses moderate temperature for balanced synthesis."""
        return 0.5
