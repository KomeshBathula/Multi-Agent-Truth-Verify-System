"""
Computed Confidence Service for the Multi-Agent Truth Verifier system.

Phase 4 Enhancement: Claim-weighted confidence scoring.

CRITICAL: This service computes confidence scores using PURE MATHEMATICS.
NO LLM involvement. Confidence is computed from measurable signals, not generated text.

Key Improvements (Phase 4):
- Claims are weighted by importance (critical > major > minor)
- Missing evidence = "uncertain" NOT "wrong"
- Percentage-based support ratio
- More balanced scoring that doesn't collapse to 0
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ClaimConfidenceSignal:
    """Confidence signal for a single claim."""
    claim_text: str
    status: str  # SUPPORTED, UNSUPPORTED, CONFLICTING, INSUFFICIENT, PARTIALLY_SUPPORTED
    importance: str  # critical, major, minor
    claim_confidence: float = 0.5


@dataclass
class ConfidenceSignals:
    """
    Input signals for confidence computation.
    
    Phase 4: Now includes claim-level signals.
    """
    # Legacy signals (backward compatibility)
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
    
    # Phase 4: Claim-level signals
    claim_signals: List[ClaimConfidenceSignal] = field(default_factory=list)
    total_claims: int = 0
    insufficient_count: int = 0  # Claims with insufficient evidence
    partial_count: int = 0  # Partially supported claims
    
    # Phase 4: Multi-round signals
    round_number: int = 1
    improvement_from_round_1: bool = False
    
    # Phase 4 Fix 4: Evidence consistency between rounds
    evidence_consistency_score: float = 1.0  # 0-1, 1 = fully consistent
    evidence_conflict_count: int = 0  # Number of claims with conflicting evidence


@dataclass
class ConfidenceResult:
    """Output of confidence computation."""
    confidence_score: float  # 0.0 to 1.0
    confidence_level: str    # very-low, low, medium, high, very-high
    confidence_reason: str   # Explanation of the score
    signal_breakdown: Dict[str, float]  # Individual signal contributions
    
    # Phase 4: Claim-level breakdown
    claim_breakdown: Optional[Dict[str, float]] = None


class ConfidenceService:
    """
    Computes confidence scores using MATHEMATICAL formulas, NOT LLMs.
    
    Phase 4 Improvements:
    1. Claims weighted by importance (critical=3x, major=2x, minor=1x)
    2. INSUFFICIENT evidence = neutral (0.5), not penalty
    3. Percentage-based scoring instead of raw counts
    4. More balanced formula to avoid 0.00 scores
    5. Multi-round improvement bonus
    
    This service is deterministic and transparent - the same inputs always
    produce the same confidence score. No black-box LLM judgments.
    """
    
    # Importance weights for claims
    IMPORTANCE_WEIGHTS = {
        "critical": 3.0,
        "major": 2.0,
        "minor": 1.0
    }
    
    # Status scores (how much each status contributes)
    STATUS_SCORES = {
        "SUPPORTED": 1.0,           # Full confidence boost
        "PARTIALLY_SUPPORTED": 0.6,  # Partial boost
        "INSUFFICIENT": 0.5,         # NEUTRAL - not penalty!
        "UNSUPPORTED": 0.2,          # Low but not zero
        "CONFLICTING": 0.0           # Only conflicts get zero
    }
    
    # Other weights
    WEIGHTS = {
        "evidence_retrieval_bonus": 0.05,   # Per source, max 5
        "critic_low_penalty": 0.02,         # Per flaw
        "critic_medium_penalty": 0.04,      # Per flaw
        "critic_high_penalty": 0.08,        # Per flaw
        "agreement_bonus_max": 0.10,        # Max agreement bonus
        "knowledge_gap_penalty": 0.05,      # Small penalty
        "round_improvement_bonus": 0.10,    # Bonus for improvement
        "base_score": 0.5,                  # Start at neutral
        # Fix 4: Evidence consistency penalty
        "consistency_penalty_per_conflict": 0.08,  # Per conflicting claim
        "consistency_penalty_max": 0.25            # Max penalty for inconsistency
    }
    
    def __init__(self):
        """Initialize the confidence service."""
        logger.info("Confidence service initialized (math-based, no LLM) - Phase 4")
    
    def compute_confidence(self, signals: ConfidenceSignals) -> ConfidenceResult:
        """
        Compute confidence score from input signals.
        
        Phase 4 Algorithm:
        1. Calculate weighted claim support ratio
        2. Apply critic penalty (scaled, not harsh)
        3. Add agreement bonus
        4. Apply small knowledge gap penalty
        5. Add round improvement bonus if applicable
        
        Args:
            signals: ConfidenceSignals object with all input data
        
        Returns:
            ConfidenceResult: Computed confidence with explanation
        """
        logger.info("Computing confidence score from signals (Phase 4 algorithm)")
        
        signal_breakdown = {}
        claim_breakdown = {}
        
        # STEP 1: Claim-level confidence (primary factor)
        if signals.claim_signals:
            claim_score, claim_details = self._compute_claim_weighted_score(signals.claim_signals)
            claim_breakdown = claim_details
        else:
            # Fallback to legacy counting
            claim_score = self._compute_legacy_evidence_score(signals)
        
        signal_breakdown["claim_evidence"] = claim_score
        
        # STEP 2: Critic penalty (softened)
        critic_penalty = self._compute_softened_critic_penalty(signals)
        signal_breakdown["critic"] = critic_penalty
        
        # STEP 3: Agreement bonus
        agreement_bonus = self._compute_agreement_bonus(signals)
        signal_breakdown["agreement"] = agreement_bonus
        
        # STEP 4: Knowledge gap penalty (small)
        gap_penalty = 0.0
        if signals.knowledge_gaps_present and signals.insufficient_count > signals.total_claims * 0.5:
            gap_penalty = -self.WEIGHTS["knowledge_gap_penalty"]
        signal_breakdown["knowledge_gaps"] = gap_penalty
        
        # STEP 5: Round improvement bonus
        improvement_bonus = 0.0
        if signals.round_number > 1 and signals.improvement_from_round_1:
            improvement_bonus = self.WEIGHTS["round_improvement_bonus"]
        signal_breakdown["round_improvement"] = improvement_bonus
        
        # STEP 6: Evidence retrieval bonus
        retrieval_bonus = min(signals.retrieved_evidence_count, 5) * self.WEIGHTS["evidence_retrieval_bonus"]
        signal_breakdown["retrieval_bonus"] = retrieval_bonus
        
        # STEP 7: Evidence consistency penalty (Fix 4)
        consistency_penalty = self._compute_consistency_penalty(signals)
        signal_breakdown["consistency"] = consistency_penalty
        
        # Calculate final score
        final_score = (
            claim_score +          # Primary: claim support ratio
            critic_penalty +       # Secondary: critic penalty
            agreement_bonus +      # Secondary: agreement
            gap_penalty +          # Small: knowledge gaps
            improvement_bonus +    # Bonus: multi-round improvement
            retrieval_bonus +      # Small: evidence retrieval
            consistency_penalty    # Fix 4: evidence consistency penalty
        )
        
        # Clamp to [0.0, 1.0]
        final_score = max(0.0, min(1.0, final_score))
        
        # Fix 2: Confidence Calibration - cap based on evidence quality
        # Prevents unrealistic confidence (e.g., 0.98) when evidence is weak
        final_score, cap_applied = self._apply_confidence_cap(final_score, signals)
        if cap_applied:
            signal_breakdown["confidence_cap"] = -0.01  # Mark that cap was applied
        
        # Determine confidence level
        confidence_level = self._score_to_level(final_score)
        
        # Generate explanation
        confidence_reason = self._generate_reason(final_score, signals, signal_breakdown)
        
        logger.info(f"Computed confidence: {final_score:.2f} ({confidence_level})")
        
        return ConfidenceResult(
            confidence_score=final_score,
            confidence_level=confidence_level,
            confidence_reason=confidence_reason,
            signal_breakdown=signal_breakdown,
            claim_breakdown=claim_breakdown if claim_breakdown else None
        )
    
    def _compute_claim_weighted_score(
        self, 
        claim_signals: List[ClaimConfidenceSignal]
    ) -> tuple[float, Dict[str, float]]:
        """
        Compute weighted score based on individual claims.
        
        Formula:
        score = Σ(claim_score * importance_weight) / Σ(importance_weight)
        
        This produces a score from 0.0 to 1.0 based on how well claims are supported.
        """
        if not claim_signals:
            return self.WEIGHTS["base_score"], {}
        
        total_weight = 0.0
        weighted_sum = 0.0
        breakdown = {}
        
        for signal in claim_signals:
            # Get importance weight
            importance_weight = self.IMPORTANCE_WEIGHTS.get(
                signal.importance.lower(), 
                self.IMPORTANCE_WEIGHTS["major"]
            )
            
            # Get status score
            status_score = self.STATUS_SCORES.get(
                signal.status.upper(),
                0.5  # Default to neutral
            )
            
            # Combine claim confidence with status
            claim_score = (status_score * 0.7) + (signal.claim_confidence * 0.3)
            
            weighted_sum += claim_score * importance_weight
            total_weight += importance_weight
            
            # Track per-claim contribution
            breakdown[signal.claim_text[:50]] = claim_score * importance_weight
        
        # Normalize to 0-1 range
        if total_weight > 0:
            final_score = weighted_sum / total_weight
        else:
            final_score = self.WEIGHTS["base_score"]
        
        return final_score, breakdown
    
    def _compute_legacy_evidence_score(self, signals: ConfidenceSignals) -> float:
        """
        Fallback: compute evidence score from counts (legacy mode).
        
        Phase 4: More balanced formula.
        """
        total = signals.supported_claims + signals.unsupported_claims + signals.conflicting_claims
        
        if total == 0:
            return self.WEIGHTS["base_score"]  # Neutral when no claims
        
        # Calculate weighted support ratio
        supported_score = signals.supported_claims * 1.0
        partial_score = signals.partial_count * 0.6 if hasattr(signals, 'partial_count') else 0
        insufficient_score = signals.insufficient_count * 0.5 if hasattr(signals, 'insufficient_count') else 0
        unsupported_score = signals.unsupported_claims * 0.2
        conflicting_score = signals.conflicting_claims * 0.0
        
        numerator = supported_score + partial_score + insufficient_score + unsupported_score + conflicting_score
        
        # Normalize
        max_possible = total * 1.0
        ratio = numerator / max_possible if max_possible > 0 else 0.5
        
        return ratio
    
    def _compute_softened_critic_penalty(self, signals: ConfidenceSignals) -> float:
        """
        Compute critic penalty (softened for Phase 4).
        
        Penalties are smaller and capped to prevent score collapse.
        """
        severity_penalty = {
            "low": self.WEIGHTS["critic_low_penalty"],
            "medium": self.WEIGHTS["critic_medium_penalty"],
            "high": self.WEIGHTS["critic_high_penalty"]
        }
        
        per_flaw_penalty = severity_penalty.get(
            signals.critic_severity.lower(),
            self.WEIGHTS["critic_medium_penalty"]
        )
        
        # Cap at 4 flaws for diminishing returns
        effective_flaws = min(signals.critic_flaws_count, 4)
        
        # Total penalty capped at -0.25 (was higher before)
        total_penalty = -(per_flaw_penalty * effective_flaws)
        return max(total_penalty, -0.25)
    
    def _compute_agreement_bonus(self, signals: ConfidenceSignals) -> float:
        """
        Compute agreement bonus between agents.
        """
        # Alignment: 0.0 = conflict, 1.0 = agreement
        if signals.generator_critic_alignment > 0.5:
            # Bonus for agreement
            excess = signals.generator_critic_alignment - 0.5
            return excess * 2 * self.WEIGHTS["agreement_bonus_max"]
        else:
            # Small penalty for disagreement (but not harsh)
            deficit = 0.5 - signals.generator_critic_alignment
            return -deficit * self.WEIGHTS["agreement_bonus_max"]
    
    def _compute_consistency_penalty(self, signals: ConfidenceSignals) -> float:
        """
        Compute penalty for evidence inconsistency between rounds (Fix 4).
        
        If Round 1 and Round 2 evidence assessments conflict, reduce confidence.
        This indicates unstable or unreliable evidence.
        
        Args:
            signals: ConfidenceSignals with consistency data
        
        Returns:
            float: Negative penalty (or 0 if consistent)
        """
        # No penalty if evidence is consistent
        if signals.evidence_consistency_score >= 0.9:
            return 0.0
        
        # Penalty based on number of conflicts
        per_conflict_penalty = self.WEIGHTS["consistency_penalty_per_conflict"]
        max_penalty = self.WEIGHTS["consistency_penalty_max"]
        
        # Calculate penalty from conflict count
        conflict_penalty = signals.evidence_conflict_count * per_conflict_penalty
        
        # Also factor in consistency score (lower score = higher penalty)
        score_penalty = (1.0 - signals.evidence_consistency_score) * 0.15
        
        # Total penalty, capped
        total_penalty = -(conflict_penalty + score_penalty)
        
        return max(total_penalty, -max_penalty)
    
    def _apply_confidence_cap(
        self, 
        score: float, 
        signals: ConfidenceSignals
    ) -> tuple[float, bool]:
        """
        Apply confidence cap based on evidence quality (Fix 2).
        
        Prevents unrealistic high confidence (e.g., 0.98) when:
        - Evidence quality is weak
        - Many claims have insufficient evidence
        - There are unresolved critic flaws
        - Evidence consistency is low
        
        Caps:
        - Weak evidence: max 0.70
        - Moderate evidence: max 0.80  
        - Good evidence with flaws: max 0.85
        - Good evidence, no flaws: no cap (up to 1.0)
        
        Args:
            score: Current confidence score
            signals: ConfidenceSignals for quality assessment
        
        Returns:
            tuple: (capped_score, was_cap_applied)
        """
        cap = 1.0  # Default: no cap
        cap_applied = False
        
        # Calculate evidence quality indicators
        total_claims = signals.total_claims
        if total_claims == 0:
            # No claims = very uncertain, cap at 0.60
            cap = 0.60
        else:
            supported_ratio = signals.supported_claims / total_claims
            insufficient_ratio = signals.insufficient_count / total_claims
            
            # Weak evidence: < 30% supported OR > 50% insufficient
            if supported_ratio < 0.3 or insufficient_ratio > 0.5:
                cap = 0.70
            # Moderate evidence: 30-60% supported
            elif supported_ratio < 0.6:
                cap = 0.80
            # Good evidence but has critic flaws
            elif signals.critic_flaws_count > 2:
                cap = 0.85
            # Good evidence but consistency issues
            elif signals.evidence_consistency_score < 0.8:
                cap = 0.82
        
        # Apply cap if needed
        if score > cap:
            logger.info(f"Confidence cap applied: {score:.2f} → {cap:.2f} (evidence quality constraint)")
            score = cap
            cap_applied = True
        
        return score, cap_applied
    
    def _score_to_level(self, score: float) -> str:
        """Convert numeric score to confidence level."""
        if score >= 0.75:
            return "very-high"
        elif score >= 0.60:
            return "high"
        elif score >= 0.40:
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
        """
        reasons = []
        
        # Claim support ratio
        if signals.total_claims > 0:
            support_ratio = signals.supported_claims / signals.total_claims
            if support_ratio >= 0.6:
                reasons.append(f"Good claim support ({signals.supported_claims}/{signals.total_claims} claims supported)")
            elif support_ratio >= 0.3:
                reasons.append(f"Moderate claim support ({signals.supported_claims}/{signals.total_claims} claims supported)")
            else:
                reasons.append(f"Weak claim support ({signals.supported_claims}/{signals.total_claims} claims supported)")
        
        # Insufficient evidence (but NOT harshly penalized)
        if signals.insufficient_count > 0:
            reasons.append(f"{signals.insufficient_count} claims have insufficient evidence (marked uncertain)")
        
        # Conflicts
        if signals.conflicting_claims > 0:
            reasons.append(f"{signals.conflicting_claims} claims have conflicting evidence")
        
        # Critic
        if signals.critic_flaws_count > 0:
            reasons.append(f"Critic identified {signals.critic_flaws_count} flaws ({signals.critic_severity} severity)")
        
        # Round improvement
        if signals.round_number > 1:
            if signals.improvement_from_round_1:
                reasons.append("Answer improved from Round 1")
            else:
                reasons.append("Round 2 analysis complete")
        
        # Evidence consistency (Fix 4)
        if signals.evidence_conflict_count > 0:
            reasons.append(f"⚠️ {signals.evidence_conflict_count} claims have inconsistent evidence between rounds")
        elif signals.evidence_consistency_score < 0.9:
            reasons.append(f"Some evidence inconsistency detected (score: {signals.evidence_consistency_score:.2f})")
        
        # Evidence retrieval
        if signals.retrieved_evidence_count > 0:
            reasons.append(f"{signals.retrieved_evidence_count} evidence sources retrieved")
        
        reason_text = "; ".join(reasons) if reasons else "Balanced evidence assessment"
        
        return f"Confidence {score:.2f} ({self._score_to_level(score)}): {reason_text}"


# Global service instance
_confidence_service_instance = None


def get_confidence_service() -> ConfidenceService:
    """Get the global confidence service instance."""
    global _confidence_service_instance
    if _confidence_service_instance is None:
        _confidence_service_instance = ConfidenceService()
    return _confidence_service_instance
