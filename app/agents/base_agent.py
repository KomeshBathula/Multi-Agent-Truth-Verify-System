"""
Base Agent architecture for the Multi-Agent Truth Verifier system.

This module defines the abstract base class that all specialized agents
must inherit from, enforcing a consistent interface and separation of concerns.
"""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from app.models.schemas import AgentResponse
from app.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    
    All specialized agents (Generator, Critic, Evidence, Judge) must inherit
    from this class and implement the required methods.
    
    This enforces:
    - Consistent interface across all agents
    - Strict separation of responsibilities
    - Clear agent identification
    - Standardized LLM interaction flow
    
    Flow:
    1. build_prompt() - Create LLM prompt from input
    2. call_llm() - Get LLM response
    3. process_response() - Parse and structure output
    4. run() - Orchestrate the above steps
    """
    
    def __init__(self, agent_name: str):
        """
        Initialize the base agent.
        
        Args:
            agent_name: Unique identifier for this agent
        """
        self.agent_name = agent_name
        self.llm_service = get_llm_service()
        logger.info(f"{agent_name} agent initialized")
    
    @abstractmethod
    def build_prompt(self, input_data: Dict[str, Any]) -> tuple[str, Optional[str]]:
        """
        Build the LLM prompt from input data.
        
        This method MUST be implemented by all child agents.
        Each agent constructs its own specific prompt based on its role.
        
        Args:
            input_data: Dictionary containing input data for the agent
        
        Returns:
            tuple: (user_prompt, system_prompt)
                - user_prompt: The main prompt/question
                - system_prompt: Optional system-level context/instructions
        
        Raises:
            NotImplementedError: If child class doesn't implement this method
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement build_prompt()"
        )
    
    @abstractmethod
    def process_response(self, raw_response: str, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process the raw LLM response into a structured AgentResponse.
        
        This method MUST be implemented by all child agents.
        Each agent parses the LLM output according to its specific format.
        
        Args:
            raw_response: The raw text response from the LLM
            input_data: Original input data (for context/metadata)
        
        Returns:
            AgentResponse: Structured response with agent name, output, reasoning, metadata
        
        Raises:
            NotImplementedError: If child class doesn't implement this method
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement process_response()"
        )
    
    def run(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Execute the agent's complete workflow.
        
        This is the main entry point for agent execution.
        It orchestrates the flow: build prompt -> call LLM -> process response
        
        Child classes should NOT override this unless they have special needs.
        Instead, implement build_prompt() and process_response().
        
        Args:
            input_data: Dictionary containing input data for the agent
        
        Returns:
            AgentResponse: Structured response from the agent
        """
        logger.info(f"[{self.agent_name.upper()}] Starting execution")
        
        # Step 1: Build prompt
        user_prompt, system_prompt = self.build_prompt(input_data)
        logger.debug(f"[{self.agent_name.upper()}] Prompt built - Length: {len(user_prompt)}")
        
        # Step 2: Call LLM
        raw_response = self.llm_service.call_llm(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=self.get_temperature(),
            max_tokens=self.get_max_tokens()
        )
        logger.debug(f"[{self.agent_name.upper()}] LLM response received - Length: {len(raw_response)}")
        
        # Step 3: Process response
        agent_response = self.process_response(raw_response, input_data)
        logger.info(f"[{self.agent_name.upper()}] Execution completed")
        
        return agent_response
    
    def get_temperature(self) -> float:
        """
        Get the temperature setting for this agent's LLM calls.
        
        Override this in child classes to customize temperature.
        
        Returns:
            float: Temperature value (0.0 to 1.0)
        """
        return 0.7
    
    def get_max_tokens(self) -> int:
        """
        Get the max tokens setting for this agent's LLM calls.
        
        Override this in child classes to customize token limit.
        
        Returns:
            int: Maximum tokens for response
        """
        return 1500
    
    def get_agent_name(self) -> str:
        """
        Get the agent's identifier.
        
        Returns:
            str: The agent's name
        """
        return self.agent_name
