"""
Multi-Round Pipeline Service for the Multi-Agent Truth Verifier system.

Phase 4 Enhancement: Iterative debate with claim-level verification.

Pipeline Flow:
  ROUND 1: Generator → Critic → Evidence
  ROUND 2: Generator (refined) → Critic (follow-up) → Evidence
  FINAL:  Judge (compares rounds)

This pipeline enables:
- Multi-round reasoning (think → critique → refine → re-evaluate)
- Claim-level verification
- Improvement tracking
- More realistic confidence scores
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from app.agents.generator_agent import GeneratorAgent
from app.agents.critic_agent import CriticAgent
from app.agents.evidence_agent import EvidenceAgent
from app.agents.judge_agent import JudgeAgent
from app.models.schemas import (
    FinalResponse, AgentResponse, EvidenceSummary, ConfidenceBreakdown,
    RoundOutput, ClaimAnalysis, ImprovementSummary
)
from app.services.memory_service import get_memory_service
from app.services.confidence_service import (
    get_confidence_service, ConfidenceSignals, ClaimConfidenceSignal
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EvidenceConsistencyResult:
    """Result of comparing evidence between rounds."""
    has_conflicts: bool
    conflict_count: int
    consistency_score: float  # 0-1, 1 = fully consistent
    conflict_details: List[Dict[str, Any]]
    

@dataclass
class RoundData:
    """Container for all data from one round of debate."""
    round_number: int
    generator_response: AgentResponse
    critic_response: AgentResponse
    evidence_response: AgentResponse
    claims_analysis: List[Dict[str, Any]]
    flaws_list: List[str]


class MultiRoundPipeline:
    """
    Multi-round verification pipeline with claim-level analysis.
    
    Phase 4 Features:
    - Two rounds of debate (Generator → Critic → Evidence)
    - Claim extraction and individual verification
    - Generator refinement based on feedback
    - Critic checks if flaws were fixed
    - Evidence consistency checking
    - Improved confidence scoring
    
    Pipeline:
      Round 1: G1 → C1 → E1
      Round 2: G2 (refined) → C2 (follow-up) → E2
      Final:  Judge (compares R1 vs R2)
    """
    
    # Configuration
    MIN_CRITIC_FLAWS = 2
    MAX_ROUNDS = 2
    
    def __init__(self):
        """Initialize all agents and services."""
        logger.info("Initializing Multi-Round Verification Pipeline (Phase 4)")
        
        # Agents
        self.generator = GeneratorAgent()
        self.critic = CriticAgent()
        self.evidence = EvidenceAgent()
        self.judge = JudgeAgent()
        
        # Services
        self.memory_service = get_memory_service()
        self.confidence_service = get_confidence_service()
        
        logger.info("All agents and services initialized (Phase 4)")
    
    def execute(self, query: str) -> FinalResponse:
        """
        Execute the multi-round verification pipeline.
        
        Flow:
        1. Memory: Get context from past queries
        2. ROUND 1: G1 → C1 (enforced) → E1
        3. ROUND 2: G2 (refined) → C2 (follow-up) → E2
        4. Confidence: Compute from claim-level signals
        5. Judge: Compare rounds, synthesize final answer
        6. Memory: Save result
        
        Args:
            query: The user's question to verify
        
        Returns:
            FinalResponse: Complete multi-round response
        """
        logger.info("=" * 80)
        logger.info(f"MULTI-ROUND PIPELINE - Query: '{query}'")
        logger.info("=" * 80)
        
        all_agent_outputs = []
        
        # STEP 0: Memory Retrieval
        logger.info("\n>>> STEP 0: MEMORY RETRIEVAL")
        memory_context = self.memory_service.get_memory_context(query)
        similar_queries = self.memory_service.get_similar_queries(query)
        memory_hits = len(similar_queries)
        logger.info(f"✓ Found {memory_hits} similar past queries")
        
        # ============================================================
        # ROUND 1: Initial Analysis
        # ============================================================
        logger.info("\n" + "=" * 60)
        logger.info("ROUND 1: INITIAL ANALYSIS")
        logger.info("=" * 60)
        
        round1_data = self._execute_round(
            query=query,
            round_number=1,
            memory_context=memory_context
        )
        all_agent_outputs.extend([
            round1_data.generator_response,
            round1_data.critic_response,
            round1_data.evidence_response
        ])
        
        # ============================================================
        # ROUND 2: Refinement
        # ============================================================
        logger.info("\n" + "=" * 60)
        logger.info("ROUND 2: REFINEMENT (Generator improves based on feedback)")
        logger.info("=" * 60)
        
        round2_data = self._execute_round(
            query=query,
            round_number=2,
            memory_context=memory_context,
            previous_round=round1_data
        )
        all_agent_outputs.extend([
            round2_data.generator_response,
            round2_data.critic_response,
            round2_data.evidence_response
        ])
        
        # ============================================================
        # EVIDENCE CONSISTENCY CHECK (Fix 4 - STEP 7)
        # ============================================================
        logger.info("\n>>> EVIDENCE CONSISTENCY CHECK (R1 vs R2)")
        
        consistency_result = self._check_evidence_consistency(
            round1_data, round2_data
        )
        
        if consistency_result.has_conflicts:
            logger.warning(f"⚠️ EVIDENCE CONFLICT DETECTED: {consistency_result.conflict_count} claims have inconsistent evidence")
            for detail in consistency_result.conflict_details[:3]:  # Log first 3
                logger.warning(f"  - {detail.get('claim', '')[:50]}: R1={detail.get('r1_status')} vs R2={detail.get('r2_status')}")
        else:
            logger.info(f"✓ Evidence consistent between rounds (score: {consistency_result.consistency_score:.2f})")
        
        # ============================================================
        # CONFIDENCE COMPUTATION
        # ============================================================
        logger.info("\n>>> CONFIDENCE COMPUTATION (Phase 4 Algorithm)")
        
        confidence_result = self._compute_multiround_confidence(
            round1_data, round2_data, consistency_result
        )
        logger.info(f"✓ Confidence: {confidence_result.confidence_score:.2f} ({confidence_result.confidence_level})")
        
        # ============================================================
        # JUDGE: Final Synthesis
        # ============================================================
        logger.info("\n" + "=" * 60)
        logger.info("JUDGE: FINAL SYNTHESIS (Comparing Round 1 vs Round 2)")
        logger.info("=" * 60)
        
        # Prepare judge input
        judge_input = self._prepare_judge_input(
            query, round1_data, round2_data, confidence_result
        )
        
        judge_response = self.judge.run(judge_input)
        all_agent_outputs.append(judge_response)
        logger.info(f"✓ Judge completed")
        
        # ============================================================
        # BUILD FINAL RESPONSE
        # ============================================================
        final_response = self._build_final_response(
            query=query,
            round1_data=round1_data,
            round2_data=round2_data,
            judge_response=judge_response,
            confidence_result=confidence_result,
            consistency_result=consistency_result,  # Fix 5: Pass for real improvement metrics
            all_agent_outputs=all_agent_outputs,
            memory_hits=memory_hits
        )
        
        # Save to memory
        self._save_to_memory(query, final_response)
        
        logger.info("\n" + "=" * 80)
        logger.info("PIPELINE COMPLETE")
        logger.info(f"Final Confidence: {confidence_result.confidence_score:.2f} ({confidence_result.confidence_level})")
        logger.info("=" * 80)
        
        return final_response
    
    def _execute_round(
        self,
        query: str,
        round_number: int,
        memory_context: str = "",
        previous_round: Optional[RoundData] = None
    ) -> RoundData:
        """
        Execute one round of the debate.
        
        Args:
            query: The original query
            round_number: Which round (1 or 2)
            memory_context: Context from memory
            previous_round: Data from previous round (for refinement)
        
        Returns:
            RoundData: All data from this round
        """
        logger.info(f"\n--- Round {round_number}: Generator ---")
        
        # GENERATOR
        if round_number == 1:
            # Initial generation
            generator_response = self.generator.run({
                "query": query,
                "memory_context": memory_context
            })
        else:
            # Refinement mode - previous_round is guaranteed to exist in round 2+
            assert previous_round is not None, "previous_round required for refinement"
            generator_response = self.generator.run({
                "query": query,
                "refinement_mode": True,
                "round_number": round_number,
                "original_answer": previous_round.generator_response.output,
                "critic_feedback": previous_round.critic_response.output,
                "evidence_summary": previous_round.evidence_response.output,
                "flaws_to_address": previous_round.flaws_list
            })
        
        logger.info(f"✓ Generator R{round_number}: {generator_response.output[:100]}...")
        
        # CRITIC
        logger.info(f"\n--- Round {round_number}: Critic ---")
        
        if round_number == 1:
            critic_response = self._run_critic_with_enforcement(
                query, generator_response, round_number=1
            )
        else:
            # Round 2: Check if flaws were fixed
            assert previous_round is not None, "previous_round required for round 2"
            critic_response = self.critic.run({
                "query": query,
                "generator_output": generator_response.output,
                "generator_reasoning": generator_response.reasoning,
                "round_number": round_number,
                "round1_answer": previous_round.generator_response.output,
                "round1_flaws": previous_round.flaws_list,
                "round1_critique": previous_round.critic_response.reasoning
            })
        
        # Safe metadata access
        critic_metadata = critic_response.metadata or {}
        flaws_count = critic_metadata.get('flaws_identified', 0)
        logger.info(f"✓ Critic R{round_number}: {flaws_count} flaws identified")
        
        # Extract flaws list
        flaws_list = critic_metadata.get('flaws_list', [])
        if not flaws_list:
            # Fallback: extract from reasoning
            flaws_list = self._extract_flaws_from_text(critic_response.reasoning or "")
        
        # EVIDENCE
        logger.info(f"\n--- Round {round_number}: Evidence ---")
        
        evidence_response = self.evidence.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning,
            "critic_output": critic_response.output,
            "critic_reasoning": critic_response.reasoning
        })
        
        # Safe metadata access
        evidence_metadata = evidence_response.metadata or {}
        claims_analysis = evidence_metadata.get('claims_analysis', [])
        supported_count = evidence_metadata.get('supported_count', 0)
        total_claims = evidence_metadata.get('total_claims', 0)
        logger.info(f"✓ Evidence R{round_number}: {supported_count}/{total_claims} claims supported")
        
        return RoundData(
            round_number=round_number,
            generator_response=generator_response,
            critic_response=critic_response,
            evidence_response=evidence_response,
            claims_analysis=claims_analysis,
            flaws_list=flaws_list
        )
    
    def _run_critic_with_enforcement(
        self,
        query: str,
        generator_response: AgentResponse,
        round_number: int = 1
    ) -> AgentResponse:
        """
        Run critic with enforcement (Round 1 only).
        
        Ensures minimum number of flaws are found.
        """
        critic_response = self.critic.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning,
            "round_number": round_number
        })
        
        # Safe metadata access
        critic_metadata = critic_response.metadata or {}
        flaws_count = critic_metadata.get('flaws_identified', 0)
        
        # Enforcement: Re-run if too lenient
        if flaws_count < self.MIN_CRITIC_FLAWS:
            logger.warning(f"⚠️ CRITIC ENFORCEMENT: Only {flaws_count} flaws. Re-running...")
            
            critic_response = self.critic.run({
                "query": query,
                "generator_output": generator_response.output,
                "generator_reasoning": generator_response.reasoning,
                "round_number": round_number,
                "enforcement_mode": True,
                "enforcement_message": (
                    f"You found only {flaws_count} flaws. "
                    f"Find at least {self.MIN_CRITIC_FLAWS}. Dig deeper!"
                )
            })
        
        return critic_response
    
    def _check_evidence_consistency(
        self,
        round1_data: RoundData,
        round2_data: RoundData
    ) -> EvidenceConsistencyResult:
        """
        Compare evidence between Round 1 and Round 2 (Fix 4 - STEP 7).
        
        Detects:
        - Claims that changed status between rounds (e.g., SUPPORTED → UNSUPPORTED)
        - Conflicting evidence assessments
        
        If conflicts found: reduces confidence and flags inconsistency.
        
        Args:
            round1_data: Data from Round 1
            round2_data: Data from Round 2
        
        Returns:
            EvidenceConsistencyResult: Consistency analysis
        """
        conflict_details = []
        
        # Build lookup from R1 claims by normalized text
        r1_claims_by_text = {}
        for claim in round1_data.claims_analysis:
            text = claim.get('claim', '').lower().strip()
            if text:
                r1_claims_by_text[text] = claim
        
        # Compare R2 claims against R1
        consistent_count = 0
        conflict_count = 0
        
        for r2_claim in round2_data.claims_analysis:
            r2_text = r2_claim.get('claim', '').lower().strip()
            r2_status = r2_claim.get('status', 'INSUFFICIENT')
            
            # Find matching R1 claim (exact or similar)
            r1_claim = r1_claims_by_text.get(r2_text)
            
            # If no exact match, try fuzzy matching
            if not r1_claim:
                r1_claim = self._find_similar_claim(r2_text, r1_claims_by_text)
            
            if r1_claim:
                r1_status = r1_claim.get('status', 'INSUFFICIENT')
                
                # Check for status conflict
                if self._is_status_conflict(r1_status, r2_status):
                    conflict_count += 1
                    conflict_details.append({
                        'claim': r2_claim.get('claim', ''),
                        'r1_status': r1_status,
                        'r2_status': r2_status,
                        'conflict_type': self._get_conflict_type(r1_status, r2_status)
                    })
                else:
                    consistent_count += 1
            else:
                # New claim in R2, no conflict
                consistent_count += 1
        
        # Calculate consistency score (0-1)
        total_compared = consistent_count + conflict_count
        if total_compared > 0:
            consistency_score = consistent_count / total_compared
        else:
            consistency_score = 1.0  # No claims to compare = consistent
        
        return EvidenceConsistencyResult(
            has_conflicts=conflict_count > 0,
            conflict_count=conflict_count,
            consistency_score=consistency_score,
            conflict_details=conflict_details
        )
    
    def _find_similar_claim(
        self,
        target_text: str,
        claims_dict: Dict[str, Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        """
        Find a similar claim using word overlap.
        
        Args:
            target_text: The claim text to match
            claims_dict: Dictionary of claims by text
        
        Returns:
            Matching claim dict or None
        """
        target_words = set(target_text.split())
        best_match = None
        best_overlap = 0.0
        
        for text, claim in claims_dict.items():
            claim_words = set(text.split())
            if not claim_words:
                continue
            
            # Jaccard similarity
            intersection = len(target_words & claim_words)
            union = len(target_words | claim_words)
            overlap = intersection / union if union > 0 else 0
            
            if overlap > 0.5 and overlap > best_overlap:  # 50% threshold
                best_overlap = overlap
                best_match = claim
        
        return best_match
    
    def _is_status_conflict(self, status1: str, status2: str) -> bool:
        """
        Determine if two statuses represent a conflict.
        
        Conflicts:
        - SUPPORTED vs UNSUPPORTED
        - SUPPORTED vs CONFLICTING
        - Any status vs its opposite
        """
        # Normalize
        s1, s2 = status1.upper(), status2.upper()
        
        # Same status = no conflict
        if s1 == s2:
            return False
        
        # INSUFFICIENT doesn't conflict with anything (it's neutral)
        if 'INSUFFICIENT' in (s1, s2):
            return False
        
        # PARTIALLY_SUPPORTED doesn't strongly conflict
        if 'PARTIALLY' in s1 or 'PARTIALLY' in s2:
            # Only conflict if the other is UNSUPPORTED or CONFLICTING
            non_partial = s1 if 'PARTIALLY' not in s1 else s2
            return non_partial in ('UNSUPPORTED', 'CONFLICTING')
        
        # Strong conflicts
        conflict_pairs = [
            ('SUPPORTED', 'UNSUPPORTED'),
            ('SUPPORTED', 'CONFLICTING'),
        ]
        
        for pair in conflict_pairs:
            if (s1, s2) in [(pair[0], pair[1]), (pair[1], pair[0])]:
                return True
        
        return False
    
    def _get_conflict_type(self, status1: str, status2: str) -> str:
        """Describe the type of conflict."""
        s1, s2 = status1.upper(), status2.upper()
        
        if 'SUPPORTED' in s1 and 'UNSUPPORTED' in s2:
            return "FLIP_TO_UNSUPPORTED"
        elif 'UNSUPPORTED' in s1 and 'SUPPORTED' in s2:
            return "FLIP_TO_SUPPORTED"
        elif 'CONFLICTING' in s1 or 'CONFLICTING' in s2:
            return "EVIDENCE_CONFLICT"
        else:
            return "STATUS_CHANGE"
    
    def _compute_multiround_confidence(
        self,
        round1_data: RoundData,
        round2_data: RoundData,
        consistency_result: Optional[EvidenceConsistencyResult] = None
    ) -> Any:
        """
        Compute confidence using Phase 4 algorithm.
        
        Uses claim-level signals and multi-round improvement.
        """
        # Extract evidence metadata from Round 2 (final)
        r2_evidence = round2_data.evidence_response.metadata or {}
        r2_critic = round2_data.critic_response.metadata or {}
        
        # Build claim-level signals
        claim_signals = []
        for claim_dict in round2_data.claims_analysis:
            claim_signals.append(ClaimConfidenceSignal(
                claim_text=claim_dict.get('claim', ''),
                status=claim_dict.get('status', 'INSUFFICIENT'),
                importance=claim_dict.get('importance', 'major'),
                claim_confidence=claim_dict.get('confidence', 0.5)
            ))
        
        # Determine if there was improvement
        r1_flaws = len(round1_data.flaws_list)
        r2_flaws_resolved = r2_critic.get('flaws_fixed', 0)
        r2_flaws_unresolved = r2_critic.get('flaws_unresolved', 0)
        improvement = r2_critic.get('improvement_assessment', 'SOME')
        has_improvement = improvement in ['SIGNIFICANT', 'SOME'] and r2_flaws_resolved > 0
        
        # Calculate agreement
        r2_severity = r2_critic.get('severity', 'medium')
        agreement = 0.6 if r2_severity == 'low' else 0.4 if r2_severity == 'medium' else 0.2
        
        # Build signals
        signals = ConfidenceSignals(
            # Evidence counts
            supported_claims=r2_evidence.get('supported_count', 0),
            unsupported_claims=r2_evidence.get('unsupported_count', 0),
            conflicting_claims=r2_evidence.get('conflicting_count', 0),
            retrieved_evidence_count=r2_evidence.get('retrieved_evidence_count', 0),
            # Critic
            critic_severity=r2_severity,
            critic_flaws_count=r2_flaws_unresolved + r2_evidence.get('conflicting_count', 0),
            # Agreement
            generator_critic_alignment=agreement,
            # Additional
            knowledge_gaps_present=bool(r2_evidence.get('knowledge_gaps')),
            insufficient_evidence=r2_evidence.get('insufficient_count', 0) > 0,
            # Phase 4 fields
            claim_signals=claim_signals,
            total_claims=r2_evidence.get('total_claims', 0),
            insufficient_count=r2_evidence.get('insufficient_count', 0),
            partial_count=r2_evidence.get('partial_count', 0),
            round_number=2,
            improvement_from_round_1=has_improvement,
            # Fix 4: Evidence consistency between rounds
            evidence_consistency_score=consistency_result.consistency_score if consistency_result else 1.0,
            evidence_conflict_count=consistency_result.conflict_count if consistency_result else 0
        )
        
        return self.confidence_service.compute_confidence(signals)
    
    def _prepare_judge_input(
        self,
        query: str,
        round1_data: RoundData,
        round2_data: RoundData,
        confidence_result: Any
    ) -> Dict[str, Any]:
        """Prepare input data for the Judge agent."""
        r2_critic = round2_data.critic_response.metadata or {}
        
        return {
            "query": query,
            # Round 1
            "round1_answer": round1_data.generator_response.output,
            "round1_critique": round1_data.critic_response.reasoning,
            "round1_evidence": round1_data.evidence_response.output,
            # Round 2
            "round2_answer": round2_data.generator_response.output,
            "round2_critique": round2_data.critic_response.reasoning,
            "round2_evidence": round2_data.evidence_response.output,
            # Confidence
            "computed_confidence": confidence_result.confidence_score,
            "confidence_reason": confidence_result.confidence_reason,
            # Claims
            "claims_analysis": round2_data.claims_analysis,
            # Improvement
            "improvement_assessment": r2_critic.get('improvement_assessment', 'UNKNOWN'),
            "flaws_resolved": r2_critic.get('flaws_fixed', 0),
            "flaws_unresolved": r2_critic.get('flaws_unresolved', 0)
        }
    
    def _compute_real_improvement(
        self,
        round1_data: RoundData,
        round2_data: RoundData,
        r1_evidence: Dict[str, Any],
        r2_evidence: Dict[str, Any],
        consistency_result: EvidenceConsistencyResult
    ) -> Dict[str, Any]:
        """
        Compute REAL improvement metrics (Fix 5).
        
        Measures actual improvement, not just "looks better":
        - Flaws reduced (C1 → C2)
        - Unsupported claims reduced
        - Support ratio improved
        - Evidence consistency
        
        Args:
            round1_data: Data from Round 1
            round2_data: Data from Round 2
            r1_evidence: Round 1 evidence metadata
            r2_evidence: Round 2 evidence metadata
            consistency_result: Evidence consistency analysis
        
        Returns:
            Dict with improvement metrics
        """
        # Extract metrics from both rounds
        r1_unsupported = r1_evidence.get('unsupported_count', 0)
        r2_unsupported = r2_evidence.get('unsupported_count', 0)
        
        r1_supported = r1_evidence.get('supported_count', 0)
        r2_supported = r2_evidence.get('supported_count', 0)
        
        r1_total = r1_evidence.get('total_claims', 1)
        r2_total = r2_evidence.get('total_claims', 1)
        
        r1_flaws = len(round1_data.flaws_list)
        r2_flaws = len(round2_data.flaws_list)
        
        # Calculate ratios
        r1_support_ratio = r1_supported / max(r1_total, 1)
        r2_support_ratio = r2_supported / max(r2_total, 1)
        
        # Calculate improvements
        unsupported_reduction = max(0, r1_unsupported - r2_unsupported)
        support_improvement = r2_support_ratio - r1_support_ratio
        flaw_reduction = max(0, r1_flaws - r2_flaws)
        
        # Compute overall improvement score (0-1)
        # Weighted combination of:
        # - Flaw reduction (30%)
        # - Support ratio improvement (30%)
        # - Unsupported claim reduction (20%)
        # - Evidence consistency (20%)
        
        flaw_score = min(1.0, flaw_reduction / max(r1_flaws, 1)) if r1_flaws > 0 else 0.5
        support_score = min(1.0, max(0, support_improvement + 0.5))  # Center at 0.5
        unsupported_score = min(1.0, unsupported_reduction / max(r1_unsupported, 1)) if r1_unsupported > 0 else 0.5
        consistency_score = consistency_result.consistency_score
        
        improvement_score = (
            flaw_score * 0.30 +
            support_score * 0.30 +
            unsupported_score * 0.20 +
            consistency_score * 0.20
        )
        
        # Build key changes list
        key_changes = []
        if flaw_reduction > 0:
            key_changes.append(f"Reduced flaws from {r1_flaws} to {r2_flaws}")
        if unsupported_reduction > 0:
            key_changes.append(f"Reduced unsupported claims by {unsupported_reduction}")
        if support_improvement > 0.1:
            key_changes.append(f"Improved support ratio by {support_improvement:.0%}")
        if not key_changes:
            if support_improvement < -0.1:
                key_changes.append("Warning: Support ratio decreased in R2")
            else:
                key_changes.append("Minor refinements made")
        
        logger.info(f"Real improvement score: {improvement_score:.2f}")
        
        return {
            'r1_unsupported': r1_unsupported,
            'r2_unsupported': r2_unsupported,
            'unsupported_reduction': unsupported_reduction,
            'r1_support_ratio': r1_support_ratio,
            'r2_support_ratio': r2_support_ratio,
            'support_improvement': support_improvement,
            'flaw_reduction': flaw_reduction,
            'improvement_score': improvement_score,
            'key_changes': key_changes
        }
    
    def _assess_improvement_level(self, improvement_data: Dict[str, Any]) -> str:
        """
        Assess improvement level from real metrics (Fix 5).
        
        Returns: SIGNIFICANT, SOME, NONE, or REGRESSION
        """
        score = improvement_data.get('improvement_score', 0.0)
        support_improvement = improvement_data.get('support_improvement', 0.0)
        
        # Check for regression
        if support_improvement < -0.2:
            return "REGRESSION"
        
        # Assess based on score
        if score >= 0.7:
            return "SIGNIFICANT"
        elif score >= 0.4:
            return "SOME"
        else:
            return "NONE"
    
    def _build_final_response(
        self,
        query: str,
        round1_data: RoundData,
        round2_data: RoundData,
        judge_response: AgentResponse,
        confidence_result: Any,
        consistency_result: EvidenceConsistencyResult,  # Fix 5
        all_agent_outputs: List[AgentResponse],
        memory_hits: int
    ) -> FinalResponse:
        """Build the final response with all Phase 4 data."""
        r1_evidence = round1_data.evidence_response.metadata or {}
        r2_evidence = round2_data.evidence_response.metadata or {}
        r2_critic = round2_data.critic_response.metadata or {}
        
        # Build Round outputs
        round1_output = RoundOutput(
            round_number=1,
            generator_output=round1_data.generator_response,
            critic_output=round1_data.critic_response,
            evidence_output=round1_data.evidence_response,
            claims_analysis=[ClaimAnalysis(**c) for c in round1_data.claims_analysis] if round1_data.claims_analysis else []
        )
        
        round2_output = RoundOutput(
            round_number=2,
            generator_output=round2_data.generator_response,
            critic_output=round2_data.critic_response,
            evidence_output=round2_data.evidence_response,
            claims_analysis=[ClaimAnalysis(**c) for c in round2_data.claims_analysis] if round2_data.claims_analysis else []
        )
        
        # Build claims analysis
        claims_analysis = [
            ClaimAnalysis(**c) for c in round2_data.claims_analysis
        ] if round2_data.claims_analysis else []
        
        # Fix 5: Compute real improvement metrics
        real_improvement = self._compute_real_improvement(
            round1_data, round2_data, r1_evidence, r2_evidence, consistency_result
        )
        
        # Build improvement summary with real metrics
        judge_metadata = judge_response.metadata or {}
        improvement_summary = ImprovementSummary(
            round1_quality=judge_metadata.get('round1_quality', 'UNKNOWN'),
            round2_quality=judge_metadata.get('round2_quality', 'UNKNOWN'),
            improvement_level=self._assess_improvement_level(real_improvement),  # Fix 5: Data-driven
            flaws_resolved=r2_critic.get('flaws_fixed', 0),
            flaws_unresolved=r2_critic.get('flaws_unresolved', 0),
            new_flaws_found=r2_critic.get('new_flaws', 0),
            key_changes=real_improvement.get('key_changes', []),
            # Fix 5: Real improvement metrics
            r1_unsupported_claims=real_improvement.get('r1_unsupported', 0),
            r2_unsupported_claims=real_improvement.get('r2_unsupported', 0),
            unsupported_reduction=real_improvement.get('unsupported_reduction', 0),
            r1_supported_ratio=real_improvement.get('r1_support_ratio', 0.0),
            r2_supported_ratio=real_improvement.get('r2_support_ratio', 0.0),
            support_improvement=real_improvement.get('support_improvement', 0.0),
            evidence_consistency_score=consistency_result.consistency_score,
            real_improvement_score=real_improvement.get('improvement_score', 0.0)
        )
        
        # Build evidence summary
        evidence_summary = EvidenceSummary(
            supported_claims=[c.claim for c in claims_analysis if c.status == 'SUPPORTED'],
            unsupported_claims=[c.claim for c in claims_analysis if c.status == 'UNSUPPORTED'],
            conflicting_claims=[c.claim for c in claims_analysis if c.status == 'CONFLICTING'],
            insufficient_claims=[c.claim for c in claims_analysis if c.status == 'INSUFFICIENT'],
            sources_used=r2_evidence.get('sources_used', []),
            evidence_count=r2_evidence.get('retrieved_evidence_count', 0),
            knowledge_gaps=r2_evidence.get('knowledge_gaps', ''),
            total_claims=len(claims_analysis),
            support_ratio=r2_evidence.get('supported_ratio', 0.0)
        )
        
        # Build confidence breakdown
        confidence_breakdown = ConfidenceBreakdown(
            claim_evidence=confidence_result.signal_breakdown.get('claim_evidence', 0.0),
            critic_penalty=confidence_result.signal_breakdown.get('critic', 0.0),
            agreement_bonus=confidence_result.signal_breakdown.get('agreement', 0.0),
            retrieval_bonus=confidence_result.signal_breakdown.get('retrieval_bonus', 0.0),
            round_improvement=confidence_result.signal_breakdown.get('round_improvement', 0.0),
            knowledge_gaps=confidence_result.signal_breakdown.get('knowledge_gaps', 0.0),
            evidence_contribution=confidence_result.signal_breakdown.get('claim_evidence', 0.0),
            other_factors={}
        )
        
        # Build reasoning trace
        reasoning_trace = self._build_reasoning_trace(all_agent_outputs)
        
        return FinalResponse(
            query=query,
            final_answer=judge_response.output,
            confidence_score=confidence_result.confidence_score,
            confidence_level=confidence_result.confidence_level,
            confidence_reason=confidence_result.confidence_reason,
            round_1_output=round1_output,
            round_2_output=round2_output,
            claims_analysis=claims_analysis,
            improvement_summary=improvement_summary,
            evidence_summary=evidence_summary,
            sources_used=r2_evidence.get('sources_used', []),
            agent_outputs=all_agent_outputs,
            reasoning_trace=reasoning_trace,
            memory_hits=memory_hits,
            confidence_breakdown=confidence_breakdown
        )
    
    def _build_reasoning_trace(self, agent_outputs: List[AgentResponse]) -> str:
        """Build a complete reasoning trace."""
        trace_parts = []
        for response in agent_outputs:
            round_info = response.metadata.get('round', '') if response.metadata else ''
            trace_parts.append(
                f"[{response.agent.upper()} R{round_info}]\n"
                f"Output: {response.output[:200]}...\n"
            )
        return "\n".join(trace_parts)
    
    def _extract_flaws_from_text(self, text: str) -> List[str]:
        """Extract flaws from critic response text."""
        flaws = []
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-')):
                flaw = line.lstrip('0123456789.-) ').strip()
                if len(flaw) > 10 and any(word in flaw.lower() for word in ['flaw', 'issue', 'problem', 'error', 'weakness']):
                    flaws.append(flaw[:150])
        return flaws[:10]
    
    def _save_to_memory(self, query: str, response: FinalResponse):
        """Save the query result to memory."""
        try:
            # Extract flaws as list of strings (memory_service expects List[str])
            critic_flaws_list: List[str] = []
            if response.improvement_summary:
                # Build a list of flaw descriptions
                unresolved = response.improvement_summary.flaws_unresolved
                if unresolved > 0:
                    critic_flaws_list.append(f"{unresolved} unresolved flaws from Round 2")
                new_flaws = response.improvement_summary.new_flaws_found
                if new_flaws > 0:
                    critic_flaws_list.append(f"{new_flaws} new flaws found in Round 2")
            
            self.memory_service.save_query(
                query=query,
                final_answer=response.final_answer,
                confidence_score=response.confidence_score,
                confidence_level=response.confidence_level,
                critic_flaws=critic_flaws_list,
                supported_claims_count=len(response.evidence_summary.supported_claims) if response.evidence_summary else 0,
                unsupported_claims_count=len(response.evidence_summary.unsupported_claims) if response.evidence_summary else 0,
                sources_used=response.sources_used
            )
            logger.info("✓ Saved to memory")
        except Exception as e:
            logger.warning(f"Failed to save to memory: {e}")


# Create alias for backward compatibility
VerificationPipeline = MultiRoundPipeline


def get_pipeline() -> MultiRoundPipeline:
    """Get a new pipeline instance."""
    return MultiRoundPipeline()
