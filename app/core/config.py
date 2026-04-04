"""
Core configuration for the Multi-Agent Truth Verifier system.

This module contains all application configuration settings,
including server settings, agent parameters, and environment variables.
"""

from pydantic_settings import BaseSettings
from typing import Optional, Literal


class Settings(BaseSettings):
    """
    Application settings with environment variable support.
    
    Attributes:
        app_name: Name of the application
        app_version: Application version
        debug: Debug mode flag
        host: Server host address
        port: Server port number
        log_level: Logging level
        llm_provider: LLM provider (groq, openai, anthropic)
        groq_api_key: Groq API key
        openai_api_key: OpenAI API key
        anthropic_api_key: Anthropic API key
        llm_model: Model name to use
    """
    
    # Application metadata
    app_name: str = "Multi-Agent Truth Verifier"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Server configuration
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Logging
    log_level: str = "INFO"
    
    # Agent configuration
    agent_timeout: int = 30  # seconds
    
    # LLM Provider configuration
    llm_provider: str = "groq"  # Options: groq, openai, anthropic
    llm_model: Optional[str] = None  # Model name (uses provider default if not set)
    
    # API Keys (optional - only the one for chosen provider is required)
    groq_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    
    class Config:
        """Pydantic config class."""
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields in .env file


# Global settings instance
settings = Settings()
