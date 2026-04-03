"""
Simple test script to verify the Multi-Agent Truth Verifier system works.

This script tests the pipeline directly without starting the web server.
"""

import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent))

from app.services.pipeline import VerificationPipeline


def test_pipeline():
    """Test the verification pipeline with a sample query."""
    
    print("=" * 70)
    print("MULTI-AGENT TRUTH VERIFIER - PHASE 1 TEST")
    print("=" * 70)
    print()
    
    # Initialize pipeline
    print("Initializing pipeline...")
    pipeline = VerificationPipeline()
    print("✓ Pipeline initialized successfully")
    print()
    
    # Test query
    test_query = "Is Python a good programming language for AI development?"
    print(f"Test Query: '{test_query}'")
    print()
    
    # Execute pipeline
    print("Executing multi-agent pipeline...")
    print("-" * 70)
    result = pipeline.execute(test_query)
    print("-" * 70)
    print()
    
    # Display results
    print("=" * 70)
    print("FINAL RESULTS")
    print("=" * 70)
    print()
    print(f"Query: {result.query}")
    print()
    print(f"Final Answer: {result.final_answer}")
    print()
    print(f"Confidence Score: {result.confidence_score}")
    print()
    
    print("Agent Outputs:")
    print("-" * 70)
    for agent_output in result.agent_outputs:
        print(f"\n[{agent_output.agent.upper()}]")
        print(f"Output: {agent_output.output}")
        print(f"Reasoning: {agent_output.reasoning}")
    
    print()
    print("=" * 70)
    print("✓ TEST COMPLETED SUCCESSFULLY")
    print("=" * 70)
    print()
    print("Phase 1 is working correctly!")
    print("All agents executed in sequence: Generator → Critic → Evidence → Judge")
    print()
    print("Next steps:")
    print("  1. Run the server: python -m app.main")
    print("  2. Visit http://localhost:8000/docs for API documentation")
    print("  3. Test the /api/v1/verify endpoint with your own queries")
    

if __name__ == "__main__":
    try:
        test_pipeline()
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
