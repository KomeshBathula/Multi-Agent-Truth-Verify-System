"""
Centralized LLM Service for the Multi-Agent Truth Verifier system.

This module provides a single point of contact for all LLM API calls.
NO agent should directly call LLM APIs - all calls must go through this service.

Supports:
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
- Groq (Llama 3) - RECOMMENDED for fast, free inference

Phase 4 Enhancements:
- Fix 3: Exponential backoff retry for 429 rate limit errors
- Fallback models: Automatically switches to backup models on rate limits
- Model rotation: Cycles through available models to maximize throughput
"""

import os
import time
import logging
from typing import Optional, List, Tuple
from enum import Enum
from dataclasses import dataclass

# Configure logging
logger = logging.getLogger(__name__)

# Retry configuration (Fix 3)
MAX_RETRIES = 3  # Per model (reduced since we have fallbacks)
INITIAL_BACKOFF_SECONDS = 1.0
MAX_BACKOFF_SECONDS = 30.0
BACKOFF_MULTIPLIER = 2.0


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GROQ = "groq"  # Fast inference with Llama 3


@dataclass
class ModelConfig:
    """Configuration for a model with fallback chain."""
    provider: LLMProvider
    model: str
    description: str
    tokens_per_day: int = 0  # 0 = unknown/unlimited
    priority: int = 1  # Lower = higher priority


# Groq model fallback chain (ordered by quality/preference)
# Only includes models confirmed active as of 2024
GROQ_MODELS: List[ModelConfig] = [
    ModelConfig(
        provider=LLMProvider.GROQ,
        model="llama-3.3-70b-versatile",
        description="Best quality, 70B parameters",
        tokens_per_day=100000,
        priority=1
    ),
    ModelConfig(
        provider=LLMProvider.GROQ,
        model="llama-3.1-8b-instant",
        description="Fast 8B model, higher limits",
        tokens_per_day=500000,
        priority=2
    ),
    ModelConfig(
        provider=LLMProvider.GROQ,
        model="gemma2-9b-it",
        description="Google Gemma 9B, good alternative",
        tokens_per_day=100000,
        priority=3
    ),
    ModelConfig(
        provider=LLMProvider.GROQ,
        model="llama-guard-3-8b",
        description="Safety-focused Llama 8B",
        tokens_per_day=100000,
        priority=4
    ),
    ModelConfig(
        provider=LLMProvider.GROQ,
        model="llama3-8b-8192",
        description="Legacy Llama 3 8B",
        tokens_per_day=100000,
        priority=5
    ),
]


class LLMService:
    """
    Centralized service for LLM API calls with fallback support.
    
    This service enforces:
    - Single point of LLM integration
    - Consistent error handling
    - Automatic fallback to backup models on rate limits
    - Logging of all LLM interactions
    - Provider abstraction
    
    Fallback Strategy:
    1. Try primary model (llama-3.3-70b-versatile)
    2. On rate limit, try next model in chain
    3. Continue until success or all models exhausted
    """
    
    def __init__(
        self,
        provider: LLMProvider = LLMProvider.GROQ,
        model: Optional[str] = None,
        enable_fallback: bool = True
    ):
        """
        Initialize LLM service.
        
        Args:
            provider: LLM provider to use (Groq, OpenAI, or Anthropic)
            model: Specific model to use (defaults to provider's best model)
            enable_fallback: Whether to enable automatic model fallback
        """
        self.provider = provider
        self.enable_fallback = enable_fallback
        
        # Track exhausted models (reset periodically)
        self._exhausted_models: set = set()
        self._exhausted_reset_time: float = 0
        
        # Set default/primary model
        if model is None:
            if provider == LLMProvider.GROQ:
                self.model = "llama-3.3-70b-versatile"
            elif provider == LLMProvider.OPENAI:
                self.model = "gpt-4"
            elif provider == LLMProvider.ANTHROPIC:
                self.model = "claude-3-sonnet-20240229"
        else:
            self.model = model
        
        # Get API keys from environment
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        
        # Initialize clients lazily
        self._openai_client = None
        self._anthropic_client = None
        self._groq_client = None
        
        # Current model tracking
        self._current_model = self.model
        
        logger.info(f"LLM Service initialized with provider: {provider}, model: {self.model}")
        if enable_fallback:
            logger.info(f"Fallback enabled with {len(GROQ_MODELS)} Groq models available")
    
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
    
    def _get_groq_client(self):
        """Lazy initialization of Groq client."""
        if self._groq_client is None:
            try:
                from groq import Groq
                self._groq_client = Groq(api_key=self.groq_api_key)
                logger.info("Groq client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Groq client: {e}")
                raise
        return self._groq_client
    
    def _reset_exhausted_if_needed(self):
        """Reset exhausted models after cooldown period (5 minutes)."""
        if time.time() - self._exhausted_reset_time > 300:  # 5 minutes
            if self._exhausted_models:
                logger.info(f"Resetting {len(self._exhausted_models)} exhausted models after cooldown")
            self._exhausted_models.clear()
            self._exhausted_reset_time = time.time()
    
    def _get_available_models(self) -> List[ModelConfig]:
        """Get list of available models (not exhausted)."""
        self._reset_exhausted_if_needed()
        
        available = [
            m for m in GROQ_MODELS 
            if m.model not in self._exhausted_models
        ]
        return sorted(available, key=lambda x: x.priority)
    
    def _mark_model_exhausted(self, model: str):
        """Mark a model as exhausted (rate limited)."""
        self._exhausted_models.add(model)
        logger.warning(f"Model {model} marked as exhausted. {len(GROQ_MODELS) - len(self._exhausted_models)} models remaining.")
    
    def call_llm(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1500
    ) -> str:
        """
        Make a call to the LLM with automatic fallback support.
        
        This is the ONLY method agents should use to interact with LLMs.
        
        Features:
        - Exponential backoff retry for transient errors
        - Automatic fallback to backup models on rate limits
        - Tracks exhausted models to avoid repeated failures
        
        Args:
            prompt: The user prompt/question
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
        
        Returns:
            str: The LLM's response text
        
        Raises:
            ValueError: If API key is missing
            Exception: If LLM call fails after all retries and fallbacks
        """
        logger.debug(f"LLM call initiated - Prompt length: {len(prompt)} characters")
        
        if self.provider == LLMProvider.GROQ and self.enable_fallback:
            return self._call_with_fallback(prompt, system_prompt, temperature, max_tokens)
        else:
            return self._call_single_model(
                self.model, prompt, system_prompt, temperature, max_tokens
            )
    
    def _call_with_fallback(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        Call LLM with automatic fallback to backup models.
        
        Tries each available model in priority order until success.
        """
        available_models = self._get_available_models()
        
        if not available_models:
            # All models exhausted, wait and retry with primary
            logger.warning("All models exhausted! Waiting 60s before retry...")
            time.sleep(60)
            self._exhausted_models.clear()
            available_models = self._get_available_models()
        
        last_error = None
        
        for model_config in available_models:
            try:
                logger.info(f"Trying model: {model_config.model} ({model_config.description})")
                response = self._call_single_model(
                    model_config.model, prompt, system_prompt, temperature, max_tokens
                )
                self._current_model = model_config.model
                return response
                
            except Exception as e:
                last_error = e
                error_str = str(e).lower()
                
                # Check if it's a rate limit / quota error
                is_exhausted = (
                    'tokens per day' in error_str or
                    'tpd' in error_str or
                    'quota' in error_str or
                    'daily' in error_str
                )
                
                is_rate_limit = (
                    '429' in error_str or
                    'rate limit' in error_str or
                    'rate_limit' in error_str or
                    'too many requests' in error_str
                )
                
                if is_exhausted:
                    # Model is exhausted for the day, mark and try next
                    self._mark_model_exhausted(model_config.model)
                    logger.warning(f"Model {model_config.model} exhausted, trying next...")
                    continue
                elif is_rate_limit:
                    # Transient rate limit, brief wait then try next model
                    logger.warning(f"Rate limit on {model_config.model}, trying next model...")
                    time.sleep(2)
                    continue
                else:
                    # Other error, re-raise
                    logger.error(f"Non-recoverable error on {model_config.model}: {e}")
                    raise
        
        # All models failed
        raise last_error if last_error else Exception("All LLM models failed")
    
    def _call_single_model(
        self,
        model: str,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        Call a specific model with retry logic.
        """
        last_error = None
        backoff = INITIAL_BACKOFF_SECONDS
        
        for attempt in range(MAX_RETRIES):
            try:
                if self.provider == LLMProvider.OPENAI:
                    response = self._call_openai(prompt, system_prompt, temperature, max_tokens)
                elif self.provider == LLMProvider.ANTHROPIC:
                    response = self._call_anthropic(prompt, system_prompt, temperature, max_tokens)
                elif self.provider == LLMProvider.GROQ:
                    response = self._call_groq_model(model, prompt, system_prompt, temperature, max_tokens)
                else:
                    raise ValueError(f"Unsupported provider: {self.provider}")
                
                logger.info(f"LLM call successful ({model}) - Response length: {len(response)} chars")
                return response
                
            except Exception as e:
                last_error = e
                error_str = str(e).lower()
                
                # Check for transient rate limit (not daily exhaustion)
                is_transient_rate_limit = (
                    ('429' in error_str or 'rate limit' in error_str) and
                    'tokens per day' not in error_str and
                    'tpd' not in error_str
                )
                
                if is_transient_rate_limit and attempt < MAX_RETRIES - 1:
                    logger.warning(
                        f"⚠️ Rate limit on {model} (attempt {attempt + 1}/{MAX_RETRIES}). "
                        f"Waiting {backoff:.1f}s..."
                    )
                    time.sleep(backoff)
                    backoff = min(backoff * BACKOFF_MULTIPLIER, MAX_BACKOFF_SECONDS)
                    continue
                else:
                    # Either not rate limit, or exhausted retries
                    raise
        
        raise last_error if last_error else Exception(f"LLM call to {model} failed")
    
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
    
    def _call_groq_model(
        self,
        model: str,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        Call Groq API with a specific model.
        
        Available models:
        - llama-3.3-70b-versatile (best quality)
        - llama-3.1-70b-versatile (previous gen)
        - llama-3.1-8b-instant (faster, higher limits)
        - gemma2-9b-it (Google alternative)
        - mixtral-8x7b-32768 (MoE, 32K context)
        """
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        
        client = self._get_groq_client()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content.strip()
    
    def get_current_model(self) -> str:
        """Get the current model being used."""
        return self._current_model
    
    def get_available_model_count(self) -> int:
        """Get count of available (non-exhausted) models."""
        return len(self._get_available_models())


# Global LLM service instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """
    Get the global LLM service instance.
    
    Returns:
        LLMService: The configured LLM service with fallback support
    """
    global _llm_service
    
    if _llm_service is None:
        # Determine provider from environment or default to Groq
        provider_str = os.getenv("LLM_PROVIDER", "groq").lower()
        provider = LLMProvider(provider_str)
        
        model = os.getenv("LLM_MODEL")
        enable_fallback = os.getenv("LLM_ENABLE_FALLBACK", "true").lower() == "true"
        
        _llm_service = LLMService(
            provider=provider, 
            model=model,
            enable_fallback=enable_fallback
        )
    
    return _llm_service


def reset_llm_service():
    """Reset the global LLM service (useful for testing)."""
    global _llm_service
    _llm_service = None
