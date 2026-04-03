"""
Critic Agent for the Multi-Agent Truth Verifier system.

The Critic Agent challenges and finds flaws in the Generator's response.
It is designed to encourage disagreement and prevent blind agreement.

Role: Challenge assumptions, find logical flaws, identify weaknesses
"""

from typing import Any, Dict
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class CriticAgent(BaseAgent):
    """
    Critic Agent - Challenges and critiques the Generator's response.
    
    This agent's role is to be adversarial and skeptical.
    It actively looks for flaws, inconsistencies, and weak reasoning.
    
    In Phase 1: Returns placeholder/mock critiques.
    Future phases: Will implement actual critical analysis logic.
    """
    
    def __init__(self):
        """Initialize the Critic Agent."""
        super().__init__(agent_name="critic")
    
    def run(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Critique the Generator's response and identify flaws.
        
        Args:
            input_data: Dictionary containing 'generator_output' from previous agent
        
        Returns:
            AgentResponse: Critical analysis and identified flaws
        """
        generator_output = input_data.get("generator_output", "")
        
        # PHASE 1: Placeholder logic
        output = (
            f"[CRITIC] Challenging the generator's response. "
            f"Potential flaws identified: lack of evidence, unverified claims, "
            f"possible bias in reasoning."
        )
        reasoning = (
            "Applied adversarial analysis to identify weaknesses. "
            "Response requires evidence validation."
        )
        
        return AgentResponse(
            agent=self.agent_name,
            output=output,
            reasoning=reasoning,
            metadata={"phase": "1", "status": "placeholder", "flaws_found": 3}
        )
