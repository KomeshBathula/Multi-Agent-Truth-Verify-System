"""
Computed Confidence Service for the Multi-Agent Truth Verifier system.

CRITICAL: This service computes confidence scores using PURE MATHEMATICS.
NO LLM involvement. Confidence is computed from measurable signals, not generated text.

The confidence score reflects the quality and agreement of evidence, NOT LLM opinion.
"""

import logging
from typing import Dict, Any, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ConfidenceSignals:
    """Input signals for confidence computation."""
    # Evidence signals
    supported_claims: int = 0
    unsupported_claims: int = 0
    conflicting_claims: int = 0
    retrieved_evidence_count: int = 0
    
    # Critic signals
    critic_severity: str = "medium"  # low, medium, high
    critic_flaws_count: int = 0
    
    # Agent agreement signals
    generator_critic_alignment: float = 0.5  # 0.0 = total conflict, 1.0 = total agreement
    
    # Additional signals
    knowledge_gaps_present: bool = False
    insufficient_evidence: bool = False


@dataclass
class ConfidenceResult:
    """Output of confidence computation."""
    confidence_score: float  # 0.0 to 1.0
    confidence_level: str    # very-low, low, medium, high, very-high
    confidence_reason: str   # Explanation of the score
    signal_breakdown: Dict[str, float]  # Individual signal contributions


class ConfidenceService:
    """
    Computes confidence scores using MATHEMATICAL formulas, NOT LLMs.
    
    This service is deterministic and transparent - the same inputs always
    produce the same confidence score. No black-box LLM judgments.
    
    Confidence Formula:
    base_score = evidence_score * critic_penalty * agreement_bonus
    
    Where:
    - evidence_score: Ratio of supported to total claims
    - critic_penalty: Reduction based on severity of flaws
    - agreement_bonus: Boost when agents agree
    """
    
    # Weight constants (tunable)
    WEIGHTS = {
        "supported_claim": 0.25,           # Each supported claim adds points
        "unsupported_claim": -0.20,        # Each unsupported claim removes points
        "conflicting_claim": -0.30,        # Conflicts hurt confidence more
        "evidence_retrieval": 0.10,        # Having evidence sources helps
        "critic_low_severity": -0.05,      # Minor flaws, small penalty
        "critic_medium_severity": -0.15,   # Medium flaws, moderate penalty
        "critic_high_severity": -0.30,     # Major flaws, large penalty
        "agreement_bonus": 0.15,           # Agents agreeing boosts confidence
        "knowledge_gap_penalty": -0.10,    # Gaps reduce confidence
        "insufficient_evidence": -0.25     # No evidence significantly hurts
    }
    
    def __init__(self):
        """Initialize the confidence service."""
        logger.info("Confidence service initialized (math-based, no LLM)")
    
    def compute_confidence(self, signals: ConfidenceSignals) -> ConfidenceResult:
        """
        Compute confidence score from input signals.
        
        Args:
            signals: ConfidenceSignals object with all input data
        
        Returns:
            ConfidenceResult: Computed confidence with explanation
        """
        logger.info("Computing confidence score from signals")
        
        # Initialize score at 0.5 (neutral)
        base_score = 0.5
        signal_breakdown = {}
        
        # 1. Evidence Score Component
        evidence_contribution = self._compute_evidence_score(signals)
        base_score += evidence_contribution
        signal_breakdown["evidence"] = evidence_contribution
        
        # 2. Critic Penalty Component
        critic_penalty = self._compute_critic_penalty(signals)
        base_score += critic_penalty  # This is negative
        signal_breakdown["critic"] = critic_penalty
        
        # 3. Agreement Bonus Component
        agreement_contribution = self._compute_agreement_bonus(signals)
        base_score += agreement_contribution
        signal_breakdown["agreement"] = agreement_contribution
        
        # 4. Knowledge Gap Penalty
        if signals.knowledge_gaps_present:
            gap_penalty = self.WEIGHTS["knowledge_gap_penalty"]
            base_score += gap_penalty
            signal_breakdown["knowledge_gaps"] = gap_penalty
        
        # 5. Insufficient Evidence Penalty
        if signals.insufficient_evidence:
            insufficient_penalty = self.WEIGHTS["insufficient_evidence"]
            base_score += insufficient_penalty
            signal_breakdown["insufficient_evidence"] = insufficient_penalty
        
        # Clamp score to [0.0, 1.0]
        final_score = max(0.0, min(1.0, base_score))
        
        # Determine confidence level
        confidence_level = self._score_to_level(final_score)
        
        # Generate human-readable explanation
        confidence_reason = self._generate_reason(
            final_score, signals, signal_breakdown
        )
        
        logger.info(f"Computed confidence: {final_score:.2f} ({confidence_level})")
        
        return ConfidenceResult(
            confidence_score=final_score,
            confidence_level=confidence_level,
            confidence_reason=confidence_reason,
            signal_breakdown=signal_breakdown
        )
    
    def _compute_evidence_score(self, signals: ConfidenceSignals) -> float:
        """
        Compute evidence contribution to confidence.
        
        Higher supported claims = higher confidence
        Higher unsupported/conflicting claims = lower confidence
        """
        score = 0.0
        
        # Supported claims boost confidence
        score += signals.supported_claims * self.WEIGHTS["supported_claim"]
        
        # Unsupported claims reduce confidence
        score += signals.unsupported_claims * self.WEIGHTS["unsupported_claim"]
        
        # Conflicting claims hurt even more
        score += signals.conflicting_claims * self.WEIGHTS["conflicting_claim"]
        
        # Having evidence sources (even if mixed) is better than none
        if signals.retrieved_evidence_count > 0:
            score += min(signals.retrieved_evidence_count, 5) * self.WEIGHTS["evidence_retrieval"]
        
        return score
    
    def _compute_critic_penalty(self, signals: ConfidenceSignals) -> float:
        """
        Compute penalty based on critic severity.
        
        More severe criticisms = larger penalty
        """
        severity_map = {
            "low": self.WEIGHTS["critic_low_severity"],
            "medium": self.WEIGHTS["critic_medium_severity"],
            "high": self.WEIGHTS["critic_high_severity"]
        }
        
        base_penalty = severity_map.get(signals.critic_severity.lower(), 
                                       self.WEIGHTS["critic_medium_severity"])
        
        # Scale by number of flaws (but cap at 3 for diminishing returns)
        flaws_multiplier = min(signals.critic_flaws_count, 3)
        
        return base_penalty * flaws_multiplier
    
    def _compute_agreement_bonus(self, signals: ConfidenceSignals) -> float:
        """
        Compute bonus based on agent agreement.
        
        When Generator and Critic mostly agree, confidence is higher.
        Total conflict reduces confidence.
        """
        # alignment ranges from 0.0 (conflict) to 1.0 (agreement)
        # We want to reward agreement above 0.5
        if signals.generator_critic_alignment > 0.5:
            excess_agreement = signals.generator_critic_alignment - 0.5
            return excess_agreement * 2 * self.WEIGHTS["agreement_bonus"]
        else:
            # Penalize strong disagreement
            disagreement = 0.5 - signals.generator_critic_alignment
            return -disagreement * 2 * self.WEIGHTS["agreement_bonus"]
    
    def _score_to_level(self, score: float) -> str:
        """Convert numeric score to confidence level."""
        if score >= 0.8:
            return "very-high"
        elif score >= 0.65:
            return "high"
        elif score >= 0.45:
            return "medium"
        elif score >= 0.25:
            return "low"
        else:
            return "very-low"
    
    def _generate_reason(
        self, 
        score: float, 
        signals: ConfidenceSignals, 
        breakdown: Dict[str, float]
    ) -> str:
        """
        Generate human-readable explanation of confidence score.
        
        This explains WHY the score is what it is based on the signals.
        """
        reasons = []
        
        # Evidence reasoning
        if signals.supported_claims > signals.unsupported_claims:
            reasons.append(
                f"Strong evidence support ({signals.supported_claims} supported vs "
                f"{signals.unsupported_claims} unsupported claims)"
            )
        elif signals.unsupported_claims > signals.supported_claims:
            reasons.append(
                f"Weak evidence support ({signals.unsupported_claims} unsupported vs "
                f"{signals.supported_claims} supported claims)"
            )
        
        # Conflicts
        if signals.conflicting_claims > 0:
            reasons.append(
                f"Evidence conflicts detected ({signals.conflicting_claims} conflicting claims)"
            )
        
        # Critic severity
        if signals.critic_severity == "high" or signals.critic_flaws_count >= 3:
            reasons.append(
                f"Significant flaws identified by critic ({signals.critic_flaws_count} flaws, "
                f"{signals.critic_severity} severity)"
            )
        elif signals.critic_flaws_count > 0:
            reasons.append(
                f"Minor issues noted by critic ({signals.critic_flaws_count} flaws)"
            )
        
        # Agreement
        if signals.generator_critic_alignment > 0.7:
            reasons.append("High agreement between agents")
        elif signals.generator_critic_alignment < 0.3:
            reasons.append("Strong disagreement between agents")
        
        # Knowledge gaps
        if signals.insufficient_evidence:
            reasons.append("Insufficient evidence retrieved from sources")
        elif signals.knowledge_gaps_present:
            reasons.append("Some knowledge gaps remain")
        
        # Retrieval
        if signals.retrieved_evidence_count == 0:
            reasons.append("No external evidence sources found")
        elif signals.retrieved_evidence_count > 3:
            reasons.append(f"Multiple evidence sources retrieved ({signals.retrieved_evidence_count})")
        
        reason_text = "; ".join(reasons) if reasons else "Neutral evidence balance"
        
        return f"Confidence {score:.2f} ({self._score_to_level(score)}): {reason_text}"


# Global service instance
_confidence_service_instance = None


def get_confidence_service() -> ConfidenceService:
    """Get the global confidence service instance."""
    global _confidence_service_instance
    if _confidence_service_instance is None:
        _confidence_service_instance = ConfidenceService()
    return _confidence_service_instance
