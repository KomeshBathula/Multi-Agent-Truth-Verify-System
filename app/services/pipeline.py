"""
Pipeline Service for the Multi-Agent Truth Verifier system.

This module orchestrates the execution flow of all agents in sequence:
Generator → Critic → Evidence → Judge

It handles:
- Agent instantiation
- Sequential execution with proper data passing
- Logging and transparency
- Final response assembly
"""

import logging
from typing import Dict, Any
from app.agents.generator_agent import GeneratorAgent
from app.agents.critic_agent import CriticAgent
from app.agents.evidence_agent import EvidenceAgent
from app.agents.judge_agent import JudgeAgent
from app.models.schemas import FinalResponse, AgentResponse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VerificationPipeline:
    """
    Orchestrates the multi-agent verification process.
    
    This pipeline ensures:
    - Sequential execution of all agents
    - Proper data flow between agents
    - Isolation of agent responsibilities
    - Transparency in reasoning
    """
    
    def __init__(self):
        """Initialize all agents in the pipeline."""
        logger.info("Initializing Multi-Agent Verification Pipeline")
        
        # Instantiate all agents
        self.generator = GeneratorAgent()
        self.critic = CriticAgent()
        self.evidence = EvidenceAgent()
        self.judge = JudgeAgent()
        
        logger.info("All agents initialized successfully")
    
    def execute(self, query: str) -> FinalResponse:
        """
        Execute the full verification pipeline.
        
        Pipeline flow:
        1. Generator: Produces initial answer
        2. Critic: Challenges and finds flaws
        3. Evidence: Validates claims
        4. Judge: Synthesizes final answer
        
        Args:
            query: The user's question to verify
        
        Returns:
            FinalResponse: Complete structured response with all agent outputs
        """
        logger.info(f"Starting pipeline execution for query: '{query}'")
        
        # Store all agent responses for transparency
        agent_outputs = []
        
        # STEP 1: Generator Agent
        logger.info("=" * 80)
        logger.info("STEP 1: GENERATOR AGENT - Producing initial answer")
        logger.info("=" * 80)
        generator_response = self.generator.run({"query": query})
        agent_outputs.append(generator_response)
        logger.info(f"✓ Generator completed")
        logger.info(f"  Answer preview: {generator_response.output[:150]}...")
        
        # STEP 2: Critic Agent - Pass FULL structured data
        logger.info("=" * 80)
        logger.info("STEP 2: CRITIC AGENT - Challenging the Generator")
        logger.info("=" * 80)
        critic_response = self.critic.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning
        })
        agent_outputs.append(critic_response)
        logger.info(f"✓ Critic completed")
        logger.info(f"  Flaws identified: {critic_response.metadata.get('flaws_identified', 0)}")
        logger.info(f"  Critique preview: {critic_response.output[:150]}...")
        
        # STEP 3: Evidence Agent - Pass FULL structured data from both
        logger.info("=" * 80)
        logger.info("STEP 3: EVIDENCE AGENT - Validating claims")
        logger.info("=" * 80)
        evidence_response = self.evidence.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning,
            "critic_output": critic_response.output,
            "critic_reasoning": critic_response.reasoning
        })
        agent_outputs.append(evidence_response)
        logger.info(f"✓ Evidence completed")
        logger.info(f"  Well-supported claims: {evidence_response.metadata.get('well_supported_claims', 0)}")
        logger.info(f"  Unsupported claims: {evidence_response.metadata.get('unsupported_claims', 0)}")
        logger.info(f"  Analysis preview: {evidence_response.output[:150]}...")
        
        # STEP 4: Judge Agent - Pass FULL structured data from all agents
        logger.info("=" * 80)
        logger.info("STEP 4: JUDGE AGENT - Synthesizing final answer")
        logger.info("=" * 80)
        judge_response = self.judge.run({
            "query": query,
            "generator_output": generator_response.output,
            "generator_reasoning": generator_response.reasoning,
            "critic_output": critic_response.output,
            "critic_reasoning": critic_response.reasoning,
            "evidence_output": evidence_response.output,
            "evidence_reasoning": evidence_response.reasoning
        })
        agent_outputs.append(judge_response)
        logger.info(f"✓ Judge completed")
        logger.info(f"  Confidence score: {judge_response.metadata.get('confidence_score', 0.0):.2f}")
        logger.info(f"  Generator corrected: {judge_response.metadata.get('generator_corrected', False)}")
        logger.info(f"  Final answer preview: {judge_response.output[:150]}...")
        
        # Extract confidence score from judge metadata
        confidence_score = judge_response.metadata.get("confidence_score", 0.5)
        
        # Build complete reasoning trace
        reasoning_trace = self._build_reasoning_trace(agent_outputs)
        
        # Assemble final response
        final_response = FinalResponse(
            query=query,
            final_answer=judge_response.output,
            confidence_score=confidence_score,
            agent_outputs=agent_outputs,
            reasoning_trace=reasoning_trace
        )
        
        logger.info("Pipeline execution completed successfully")
        return final_response
    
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
