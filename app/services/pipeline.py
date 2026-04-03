"""
Pipeline Service for the Multi-Agent Truth Verifier system.

This module orchestrates the execution flow of all agents in sequence:
Memory Retrieval → Generator → Critic (ENFORCED) → Evidence (Grounded) → Confidence (COMPUTED) → Judge

Phase 3 Enhancements:
- Memory context injection before Generator
- Critic enforcement (re-run if too lenient)
- Evidence uses retrieval service for grounded data
- Confidence computed mathematically (no LLM)
- Judge uses computed confidence, not self-generated

It handles:
- Agent instantiation
- Sequential execution with proper data passing
- Service integration (memory, retrieval, confidence)
- Critic enforcement validation
- Final response assembly with evidence metadata
"""

import logging
from typing import Dict, Any, List
from app.agents.generator_agent import GeneratorAgent
from app.agents.critic_agent import CriticAgent
from app.agents.evidence_agent import EvidenceAgent
from app.agents.judge_agent import JudgeAgent
from app.models.schemas import FinalResponse, AgentResponse, EvidenceSummary, ConfidenceBreakdown
from app.services.memory_service import get_memory_service
from app.services.confidence_service import get_confidence_service, ConfidenceSignals

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VerificationPipeline:
    """
    Orchestrates the multi-agent verification process.
    
    Phase 3 Enhanced Pipeline:
    - Memory context injection for learning
    - Critic enforcement (must find flaws)
    - Evidence grounded in retrieval service
    - Confidence COMPUTED mathematically
    - Full evidence metadata in response
    
    This pipeline ensures:
    - Sequential execution of all agents
    - Proper data flow between agents
    - Isolation of agent responsibilities
    - Transparency in reasoning
    - Evidence grounding (no hallucination)
    - Computed confidence (no LLM opinion)
    """
    
    # Critic enforcement threshold
    MIN_CRITIC_FLAWS = 2
    
    def __init__(self):
        """Initialize all agents and services in the pipeline."""
        logger.info("Initializing Multi-Agent Verification Pipeline (Phase 3)")
        
        # Instantiate all agents
        self.generator = GeneratorAgent()
        self.critic = CriticAgent()
        self.evidence = EvidenceAgent()
        self.judge = JudgeAgent()
        
        # Initialize services
        self.memory_service = get_memory_service()
        self.confidence_service = get_confidence_service()
        
        logger.info("All agents and services initialized successfully")
    
    def execute(self, query: str) -> FinalResponse:
        """
        Execute the full verification pipeline with Phase 3 enhancements.
        
        Pipeline flow:
        1. Memory: Retrieve context from similar past queries
        2. Generator: Produces initial answer (with memory context)
        3. Critic: Challenges and finds flaws (ENFORCED)
        4. Evidence: Validates claims with GROUNDED data
        5. Confidence: COMPUTED mathematically from signals
        6. Judge: Synthesizes final answer (uses computed confidence)
        7. Memory: Save result for future learning
        
        Args:
            query: The user's question to verify
        
        Returns:
            FinalResponse: Complete structured response with evidence and computed confidence
        """
        logger.info(f"Starting pipeline execution for query: '{query}'")
        
        # Store all agent responses for transparency
        agent_outputs = []
        
        # STEP 0: Memory Retrieval - Get context from past queries
        logger.info("=" * 80)
        logger.info("STEP 0: MEMORY RETRIEVAL - Fetching context from past queries")
        logger.info("=" * 80)
        memory_context = self.memory_service.get_memory_context(query)
        similar_queries = self.memory_service.get_similar_queries(query)
        memory_hits = len(similar_queries)
        logger.info(f"✓ Memory retrieval completed - Found {memory_hits} similar past queries")
        
        # STEP 1: Generator Agent (with memory context)
        logger.info("=" * 80)
        logger.info("STEP 1: GENERATOR AGENT - Producing initial answer")
        logger.info("=" * 80)
        generator_response = self.generator.run({
            "query": query,
            "memory_context": memory_context
        })
        agent_outputs.append(generator_response)
        logger.info(f"✓ Generator completed")
        logger.info(f"  Answer preview: {generator_response.output[:150]}...")
        
        # STEP 2: Critic Agent (with ENFORCEMENT)
        logger.info("=" * 80)
        logger.info("STEP 2: CRITIC AGENT - Challenging the Generator (ENFORCED)")
        logger.info("=" * 80)
        critic_response = self._run_critic_with_enforcement(
            query, generator_response
        )
        agent_outputs.append(critic_response)
        flaws_count = critic_response.metadata.get('flaws_identified', 0)
        critic_severity = critic_response.metadata.get('severity', 'medium')
        logger.info(f"✓ Critic completed (enforcement applied)")
        logger.info(f"  Flaws identified: {flaws_count}")
        logger.info(f"  Severity: {critic_severity}")
        
        # STEP 3: Evidence Agent (with GROUNDED retrieval)
        logger.info("=" * 80)
        logger.info("STEP 3: EVIDENCE AGENT - Validating claims (GROUNDED)")
        logger.info("=" * 80)
        evidence_response = self.evidence.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning,
            "critic_output": critic_response.output,
            "critic_reasoning": critic_response.reasoning
        })
        agent_outputs.append(evidence_response)
        
        # Extract evidence metadata
        evidence_metadata = evidence_response.metadata or {}
        supported_count = evidence_metadata.get('supported_count', 0)
        unsupported_count = evidence_metadata.get('unsupported_count', 0)
        conflicting_count = evidence_metadata.get('conflicting_count', 0)
        sources_used = evidence_metadata.get('sources_used', [])
        retrieved_evidence_count = evidence_metadata.get('retrieved_evidence_count', 0)
        knowledge_gaps = evidence_metadata.get('knowledge_gaps', '')
        
        logger.info(f"✓ Evidence completed (grounded retrieval)")
        logger.info(f"  Supported claims: {supported_count}")
        logger.info(f"  Unsupported claims: {unsupported_count}")
        logger.info(f"  Conflicting claims: {conflicting_count}")
        logger.info(f"  Sources used: {len(sources_used)}")
        
        # STEP 4: Compute Confidence (MATHEMATICALLY, NOT LLM)
        logger.info("=" * 80)
        logger.info("STEP 4: CONFIDENCE COMPUTATION - Mathematical scoring (NO LLM)")
        logger.info("=" * 80)
        
        # Calculate agreement between generator and critic
        agreement = self._calculate_agreement(generator_response, critic_response)
        
        # Check for insufficient evidence
        insufficient_evidence = (
            "INSUFFICIENT" in evidence_response.output.upper() or
            retrieved_evidence_count == 0
        )
        
        # Build confidence signals
        confidence_signals = ConfidenceSignals(
            supported_claims=supported_count,
            unsupported_claims=unsupported_count,
            conflicting_claims=conflicting_count,
            retrieved_evidence_count=retrieved_evidence_count,
            critic_severity=critic_severity,
            critic_flaws_count=flaws_count,
            generator_critic_alignment=agreement,
            knowledge_gaps_present=bool(knowledge_gaps),
            insufficient_evidence=insufficient_evidence
        )
        
        # COMPUTE confidence (pure math)
        confidence_result = self.confidence_service.compute_confidence(confidence_signals)
        
        logger.info(f"✓ Confidence computed: {confidence_result.confidence_score:.2f}")
        logger.info(f"  Level: {confidence_result.confidence_level}")
        logger.info(f"  Reason: {confidence_result.confidence_reason[:100]}...")
        
        # STEP 5: Judge Agent (uses computed confidence)
        logger.info("=" * 80)
        logger.info("STEP 5: JUDGE AGENT - Synthesizing final answer")
        logger.info("=" * 80)
        judge_response = self.judge.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning,
            "critic_output": critic_response.output,
            "critic_reasoning": critic_response.reasoning,
            "evidence_output": evidence_response.output,
            "evidence_reasoning": evidence_response.reasoning,
            # Inject computed confidence (Judge should use this, not make its own)
            "computed_confidence": confidence_result.confidence_score,
            "confidence_reason": confidence_result.confidence_reason,
            "sources_used": sources_used
        })
        agent_outputs.append(judge_response)
        logger.info(f"✓ Judge completed")
        logger.info(f"  Final answer preview: {judge_response.output[:150]}...")
        
        # Build reasoning trace
        reasoning_trace = self._build_reasoning_trace(agent_outputs)
        
        # Build evidence summary
        evidence_summary = EvidenceSummary(
            supported_claims=evidence_metadata.get('supported_claims', '').split('\n') if evidence_metadata.get('supported_claims') else [],
            unsupported_claims=evidence_metadata.get('unsupported_claims', '').split('\n') if evidence_metadata.get('unsupported_claims') else [],
            conflicting_claims=evidence_metadata.get('conflicting_claims', '').split('\n') if evidence_metadata.get('conflicting_claims') else [],
            sources_used=sources_used,
            evidence_count=retrieved_evidence_count,
            knowledge_gaps=knowledge_gaps
        )
        
        # Build confidence breakdown
        confidence_breakdown = ConfidenceBreakdown(
            evidence_contribution=confidence_result.signal_breakdown.get('evidence', 0.0),
            critic_penalty=confidence_result.signal_breakdown.get('critic', 0.0),
            agreement_bonus=confidence_result.signal_breakdown.get('agreement', 0.0),
            other_factors={
                k: v for k, v in confidence_result.signal_breakdown.items()
                if k not in ['evidence', 'critic', 'agreement']
            }
        )
        
        # Assemble final response
        final_response = FinalResponse(
            query=query,
            final_answer=judge_response.output,
            confidence_score=confidence_result.confidence_score,
            confidence_level=confidence_result.confidence_level,
            confidence_reason=confidence_result.confidence_reason,
            evidence_summary=evidence_summary,
            sources_used=sources_used,
            agent_outputs=agent_outputs,
            reasoning_trace=reasoning_trace,
            memory_hits=memory_hits,
            confidence_breakdown=confidence_breakdown
        )
        
        # STEP 6: Save to Memory for future learning
        logger.info("=" * 80)
        logger.info("STEP 6: MEMORY SAVE - Storing result for future learning")
        logger.info("=" * 80)
        
        # Extract critic flaws as list
        critic_flaws = []
        if critic_response.reasoning:
            for line in critic_response.reasoning.split('\n'):
                if 'FLAW' in line.upper() or '**' in line:
                    critic_flaws.append(line.strip()[:100])
        
        query_id = self.memory_service.save_query(
            query=query,
            final_answer=judge_response.output,
            confidence_score=confidence_result.confidence_score,
            confidence_level=confidence_result.confidence_level,
            critic_flaws=critic_flaws[:5],  # Limit to top 5
            supported_claims_count=supported_count,
            unsupported_claims_count=unsupported_count,
            sources_used=sources_used
        )
        logger.info(f"✓ Saved to memory with ID: {query_id}")
        
        logger.info("=" * 80)
        logger.info("Pipeline execution completed successfully")
        logger.info(f"Final confidence: {confidence_result.confidence_score:.2f} ({confidence_result.confidence_level})")
        logger.info("=" * 80)
        
        return final_response
    
    def _run_critic_with_enforcement(
        self, 
        query: str, 
        generator_response: AgentResponse
    ) -> AgentResponse:
        """
        Run critic with enforcement - must find minimum number of flaws.
        
        If the critic is too lenient (finds fewer than MIN_CRITIC_FLAWS),
        re-run with a stronger prompt demanding deeper analysis.
        
        Args:
            query: The original query
            generator_response: The generator's response
        
        Returns:
            AgentResponse: Critic response (possibly after re-run)
        """
        # First run
        critic_response = self.critic.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning
        })
        
        flaws_count = critic_response.metadata.get('flaws_identified', 0)
        
        # ENFORCEMENT: Re-run if too lenient
        if flaws_count < self.MIN_CRITIC_FLAWS:
            logger.warning(
                f"⚠️ CRITIC ENFORCEMENT: Only {flaws_count} flaws found. "
                f"Re-running with stronger prompt (minimum {self.MIN_CRITIC_FLAWS} required)"
            )
            
            # Re-run with enforcement prompt
            critic_response = self.critic.run({
                "query": query,
                "generator_output": generator_response.output,
                "generator_reasoning": generator_response.reasoning,
                "enforcement_mode": True,
                "enforcement_message": (
                    f"ENFORCEMENT ACTIVATED: You found only {flaws_count} flaws. "
                    f"You are being TOO LENIENT. Find at least {self.MIN_CRITIC_FLAWS} "
                    "substantive flaws. Dig deeper. Challenge assumptions. "
                    "Find edge cases. Question methodology. NO ANSWER IS PERFECT."
                )
            })
            
            new_flaws = critic_response.metadata.get('flaws_identified', 0)
            logger.info(f"  After enforcement: {new_flaws} flaws identified")
        
        return critic_response
    
    def _calculate_agreement(
        self, 
        generator_response: AgentResponse, 
        critic_response: AgentResponse
    ) -> float:
        """
        Calculate agreement level between generator and critic.
        
        Simple heuristic based on severity and flaw count.
        
        Returns:
            float: Agreement score (0.0 = conflict, 1.0 = agreement)
        """
        critic_metadata = critic_response.metadata or {}
        flaws = critic_metadata.get('flaws_identified', 0)
        severity = critic_metadata.get('severity', 'medium').lower()
        
        # Base agreement starts at 0.7 (some tension expected)
        agreement = 0.7
        
        # Reduce by flaws (each flaw reduces by 0.1, capped)
        agreement -= min(flaws * 0.1, 0.4)
        
        # Severity adjustment
        if severity == 'high':
            agreement -= 0.2
        elif severity == 'low':
            agreement += 0.1
        
        return max(0.0, min(1.0, agreement))
    
    def _build_reasoning_trace(self, agent_outputs: list[AgentResponse]) -> str:
        """
        Build a complete reasoning trace from all agent outputs.
        
        Args:
            agent_outputs: List of all agent responses
        
        Returns:
            str: Formatted reasoning trace
        """
        trace_parts = []
        
        for response in agent_outputs:
            trace_parts.append(
                f"[{response.agent.upper()}]\n"
                f"Output: {response.output}\n"
                f"Reasoning: {response.reasoning}\n"
            )
        
        return "\n".join(trace_parts)
