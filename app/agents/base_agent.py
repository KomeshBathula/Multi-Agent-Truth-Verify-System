"""
Base Agent architecture for the Multi-Agent Truth Verifier system.

This module defines the abstract base class that all specialized agents
must inherit from, enforcing a consistent interface and separation of concerns.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
from app.models.schemas import AgentResponse


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    
    All specialized agents (Generator, Critic, Evidence, Judge) must inherit
    from this class and implement the run() method.
    
    This enforces:
    - Consistent interface across all agents
    - Strict separation of responsibilities
    - Clear agent identification
    """
    
    def __init__(self, agent_name: str):
        """
        Initialize the base agent.
        
        Args:
            agent_name: Unique identifier for this agent
        """
        self.agent_name = agent_name
    
    @abstractmethod
    def run(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Execute the agent's primary logic.
        
        This method MUST be implemented by all child agents.
        Each agent processes input and returns a structured response.
        
        Args:
            input_data: Dictionary containing input data for the agent
        
        Returns:
            AgentResponse: Structured response from the agent
        
        Raises:
            NotImplementedError: If child class doesn't implement this method
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement the run() method"
        )
    
    def get_agent_name(self) -> str:
        """
        Get the agent's identifier.
        
        Returns:
            str: The agent's name
        """
        return self.agent_name
