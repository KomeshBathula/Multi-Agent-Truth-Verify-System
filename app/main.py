"""
Main FastAPI application for Multi-Agent Truth Verifier system.

This is the entry point for the application. It:
- Initializes the FastAPI app
- Configures middleware and CORS
- Includes all route handlers
- Provides startup/shutdown event handlers
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import router

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A production-quality Multi-Agent Truth Verifier system with Generator, Critic, Evidence, and Judge agents.",
    debug=settings.debug
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    """
    Application startup event handler.
    
    Executed when the application starts.
    Used for initialization tasks like:
    - Database connections
    - Loading models
    - Setting up resources
    """
    logger.info("=" * 60)
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info("=" * 60)
    logger.info("Multi-Agent Pipeline Initialized:")
    logger.info("  1. Generator Agent - Produces initial answers")
    logger.info("  2. Critic Agent - Challenges and finds flaws")
    logger.info("  3. Evidence Agent - Validates claims")
    logger.info("  4. Judge Agent - Synthesizes final answer")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """
    Application shutdown event handler.
    
    Executed when the application shuts down.
    Used for cleanup tasks like:
    - Closing database connections
    - Releasing resources
    - Saving state
    """
    logger.info("=" * 60)
    logger.info(f"Shutting down {settings.app_name}")
    logger.info("=" * 60)


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on {settings.host}:{settings.port}")
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
