"""
Generator Agent for the Multi-Agent Truth Verifier system.

The Generator Agent is responsible for producing an initial answer
to the user's query. This is the first agent in the pipeline.

Role: Generate initial response/hypothesis with confidence and structure
"""

from typing import Any, Dict, Optional
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentResponse


class GeneratorAgent(BaseAgent):
    """
    Generator Agent - Produces initial answers to user queries.
    
    This agent is the first step in the verification pipeline.
    It generates a confident, structured response that will later be
    challenged by the Critic agent.
    
    Key characteristics:
    - Confident (but not overconfident)
    - Structured reasoning
    - Allows assumptions (gives Critic something to attack)
    - Does NOT self-criticize
    """
    
    def __init__(self):
        """Initialize the Generator Agent."""
        super().__init__(agent_name="generator")
    
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the LLM prompt for generating an initial answer.
        
        Args:
            input_data: Dictionary containing 'query' key
        
        Returns:
            tuple: (user_prompt, system_prompt)
        """
        query = input_data.get("query", "")
        
        system_prompt = """You are the GENERATOR agent in a multi-agent truth verification system.

Your role is to provide an INITIAL ANSWER to the user's question.

CRITICAL INSTRUCTIONS:
1. Be confident and clear in your answer
2. Provide structured reasoning for your position
3. You MAY make reasonable assumptions when necessary
4. Focus on giving a complete, coherent answer
5. DO NOT self-criticize or hedge excessively
6. Your answer will be challenged later - that's expected and good

OUTPUT FORMAT:
Provide your response in this structure:

ANSWER:
[Your clear, direct answer to the question]

REASONING:
[Step-by-step reasoning that led to this answer]
- Point 1: [reasoning]
- Point 2: [reasoning]
- Point 3: [reasoning]

ASSUMPTIONS:
[Any assumptions you're making, if applicable]

Be thorough but concise. Your goal is to provide a strong initial position."""
        
        user_prompt = f"Question: {query}"
        
        return user_prompt, system_prompt
    
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the LLM response into a structured AgentResponse.
        
        Args:
            raw_response: Raw LLM output
            input_data: Original input data
        
        Returns:
            AgentResponse: Structured response
        """
        # Extract sections from the response
        answer_section = ""
        reasoning_section = ""
        
        if "ANSWER:" in raw_response:
            parts = raw_response.split("REASONING:")
            answer_part = parts[0].replace("ANSWER:", "").strip()
            answer_section = answer_part
            
            if len(parts) > 1:
                reasoning_part = parts[1].split("ASSUMPTIONS:")[0].strip()
                reasoning_section = reasoning_part
        else:
            # Fallback if format not followed
            answer_section = raw_response[:500]
            reasoning_section = "Structured reasoning provided in answer"
        
        return AgentResponse(
            agent=self.agent_name,
            output=answer_section,
            reasoning=reasoning_section,
            metadata={
                "query": input_data.get("query", ""),
                "full_response": raw_response,
                "agent_type": "generator"
            }
        )
    
    def get_temperature(self) -> float:
        """Generator uses moderate temperature for balanced creativity."""
        return 0.7
