"""
API Routes for the Multi-Agent Truth Verifier system.

This module defines all HTTP endpoints for the application.
It handles request/response processing and delegates work to services.
"""

import logging
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import UserQuery, FinalResponse
from app.services.pipeline import VerificationPipeline

# Configure logging
logger = logging.getLogger(__name__)

# Create API router
router = APIRouter()

# Initialize pipeline (singleton pattern)
pipeline = VerificationPipeline()


@router.get("/", tags=["Health"])
async def root():
    """
    Root endpoint - Health check.
    
    Returns:
        dict: Basic API information
    """
    return {
        "message": "Multi-Agent Truth Verifier API",
        "version": "1.0.0",
        "status": "operational"
    }


@router.post(
    "/verify",
    response_model=FinalResponse,
    status_code=status.HTTP_200_OK,
    tags=["Verification"]
)
async def verify_query(user_query: UserQuery) -> FinalResponse:
    """
    Main verification endpoint.
    
    Accepts a user query and runs it through the multi-agent pipeline:
    1. Generator produces initial answer
    2. Critic challenges and finds flaws
    3. Evidence validates claims
    4. Judge synthesizes final answer with confidence score
    
    Args:
        user_query: UserQuery object containing the query to verify
    
    Returns:
        FinalResponse: Complete verification results with all agent outputs
    
    Raises:
        HTTPException: If verification pipeline fails
    """
    try:
        logger.info(f"Received verification request for query: '{user_query.query}'")
        
        # Execute the verification pipeline
        result = pipeline.execute(user_query.query)
        
        logger.info("Verification completed successfully")
        return result
        
    except Exception as e:
        logger.error(f"Verification pipeline failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Verification pipeline failed: {str(e)}"
        )


@router.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        dict: System health status
    """
    return {
        "status": "healthy",
        "pipeline": "initialized",
        "agents": ["generator", "critic", "evidence", "judge"]
    }
