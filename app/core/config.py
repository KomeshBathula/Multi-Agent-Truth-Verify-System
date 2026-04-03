"""
Core configuration for the Multi-Agent Truth Verifier system.

This module contains all application configuration settings,
including server settings, agent parameters, and environment variables.
"""

from pydantic_settings import BaseSettings
from typing import Optional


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
    
    class Config:
        """Pydantic config class."""
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
