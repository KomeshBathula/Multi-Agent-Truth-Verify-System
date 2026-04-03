"""
Centralized LLM Service for the Multi-Agent Truth Verifier system.

This module provides a single point of contact for all LLM API calls.
NO agent should directly call LLM APIs - all calls must go through this service.

Supports:
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
"""

import os
import logging
from typing import Optional
from enum import Enum

# Configure logging
logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class LLMService:
    """
    Centralized service for LLM API calls.
    
    This service enforces:
    - Single point of LLM integration
    - Consistent error handling
    - Logging of all LLM interactions
    - Provider abstraction
    """
    
    def __init__(
        self,
        provider: LLMProvider = LLMProvider.OPENAI,
        model: Optional[str] = None
    ):
        """
        Initialize LLM service.
        
        Args:
            provider: LLM provider to use (OpenAI or Anthropic)
            model: Specific model to use (defaults to provider's best model)
        """
        self.provider = provider
        
        # Set default models
        if model is None:
            if provider == LLMProvider.OPENAI:
                self.model = "gpt-4"
            elif provider == LLMProvider.ANTHROPIC:
                self.model = "claude-3-sonnet-20240229"
        else:
            self.model = model
        
        # Get API keys from environment
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        
        # Initialize clients lazily
        self._openai_client = None
        self._anthropic_client = None
        
        logger.info(f"LLM Service initialized with provider: {provider}, model: {self.model}")
    
    def _get_openai_client(self):
        """Lazy initialization of OpenAI client."""
        if self._openai_client is None:
            try:
                from openai import OpenAI
                self._openai_client = OpenAI(api_key=self.openai_api_key)
                logger.info("OpenAI client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
                raise
        return self._openai_client
    
    def _get_anthropic_client(self):
        """Lazy initialization of Anthropic client."""
        if self._anthropic_client is None:
            try:
                from anthropic import Anthropic
                self._anthropic_client = Anthropic(api_key=self.anthropic_api_key)
                logger.info("Anthropic client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Anthropic client: {e}")
                raise
        return self._anthropic_client
    
    def call_llm(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1500
    ) -> str:
        """
        Make a call to the LLM with the given prompt.
        
        This is the ONLY method agents should use to interact with LLMs.
        
        Args:
            prompt: The user prompt/question
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
        
        Returns:
            str: The LLM's response text
        
        Raises:
            ValueError: If API key is missing
            Exception: If LLM call fails
        """
        logger.info(f"LLM call initiated - Provider: {self.provider}, Model: {self.model}")
        logger.debug(f"Prompt length: {len(prompt)} characters")
        
        try:
            if self.provider == LLMProvider.OPENAI:
                response = self._call_openai(prompt, system_prompt, temperature, max_tokens)
            elif self.provider == LLMProvider.ANTHROPIC:
                response = self._call_anthropic(prompt, system_prompt, temperature, max_tokens)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
            
            logger.info(f"LLM call successful - Response length: {len(response)} characters")
            return response
            
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}", exc_info=True)
            raise
    
    def _call_openai(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Call OpenAI API."""
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        client = self._get_openai_client()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content.strip()
    
    def _call_anthropic(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Call Anthropic API."""
        if not self.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        
        client = self._get_anthropic_client()
        
        response = client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt if system_prompt else "",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return response.content[0].text.strip()


# Global LLM service instance
# This can be configured via environment variables
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """
    Get the global LLM service instance.
    
    Returns:
        LLMService: The configured LLM service
    """
    global _llm_service
    
    if _llm_service is None:
        # Determine provider from environment or default to OpenAI
        provider_str = os.getenv("LLM_PROVIDER", "openai").lower()
        provider = LLMProvider(provider_str)
        
        model = os.getenv("LLM_MODEL")
        
        _llm_service = LLMService(provider=provider, model=model)
    
    return _llm_service
