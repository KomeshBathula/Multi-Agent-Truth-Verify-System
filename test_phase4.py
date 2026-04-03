"""
Phase 4 Test Script - Multi-Round Verification Pipeline

Tests the multi-round, claim-level reasoning engine with:
1. "Hard work guarantees success"
2. "Is AI always reliable?"
3. "Is DSA useless?"

Verifications:
- Round 2 should be BETTER than Round 1
- Claims should be individually verified
- Confidence should NOT collapse to 0.00
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.pipeline import MultiRoundPipeline


def print_separator(title: str = "", char: str = "=", length: int = 80):
    """Print a separator line."""
    if title:
        print(f"\n{char * 3} {title} {char * (length - len(title) - 5)}")
    else:
        print(char * length)


def test_query(pipeline: MultiRoundPipeline, query: str, test_num: int):
    """Test a single query and display results."""
    print_separator(f"TEST {test_num}: {query}")
    print()
    
    result = pipeline.execute(query)
    
    # Basic info
    print_separator("FINAL ANSWER", "-", 60)
    print(f"Query: {result.query}")
    print(f"Answer: {result.final_answer[:500]}...")
    print()
    
    # Confidence
    print_separator("CONFIDENCE", "-", 60)
    print(f"Score: {result.confidence_score:.2f}")
    print(f"Level: {result.confidence_level}")
    print(f"Reason: {result.confidence_reason}")
    
    # Confidence breakdown
    if result.confidence_breakdown:
        print("\nBreakdown:")
        print(f"  - Claim Evidence: {result.confidence_breakdown.claim_evidence:.2f}")
        print(f"  - Critic Penalty: {result.confidence_breakdown.critic_penalty:.2f}")
        print(f"  - Agreement Bonus: {result.confidence_breakdown.agreement_bonus:.2f}")
        print(f"  - Round Improvement: {result.confidence_breakdown.round_improvement:.2f}")
    
    # Claims Analysis
    print_separator("CLAIMS ANALYSIS", "-", 60)
    if result.claims_analysis:
        for i, claim in enumerate(result.claims_analysis, 1):
            status_icon = {
                'SUPPORTED': '✓',
                'PARTIALLY_SUPPORTED': '~',
                'INSUFFICIENT': '?',
                'UNSUPPORTED': '✗',
                'CONFLICTING': '⚠'
            }.get(claim.status, '?')
            print(f"  {i}. [{status_icon}] {claim.claim[:80]}...")
            print(f"      Status: {claim.status} | Importance: {claim.importance} | Conf: {claim.confidence:.2f}")
    else:
        print("  No claims analysis available")
    
    # Round Comparison
    print_separator("ROUND COMPARISON", "-", 60)
    if result.improvement_summary:
        imp = result.improvement_summary
        print(f"  Round 1 Quality: {imp.round1_quality}")
        print(f"  Round 2 Quality: {imp.round2_quality}")
        print(f"  Improvement: {imp.improvement_level}")
        print(f"  Flaws Resolved: {imp.flaws_resolved}")
        print(f"  Flaws Unresolved: {imp.flaws_unresolved}")
        print(f"  New Flaws: {imp.new_flaws_found}")
    
    # Evidence Summary
    print_separator("EVIDENCE SUMMARY", "-", 60)
    if result.evidence_summary:
        ev = result.evidence_summary
        print(f"  Total Claims: {ev.total_claims}")
        print(f"  Supported: {len(ev.supported_claims)}")
        print(f"  Unsupported: {len(ev.unsupported_claims)}")
        print(f"  Conflicting: {len(ev.conflicting_claims)}")
        print(f"  Insufficient: {len(ev.insufficient_claims)}")
        print(f"  Support Ratio: {ev.support_ratio:.2f}")
        if ev.knowledge_gaps:
            print(f"  Knowledge Gaps: {ev.knowledge_gaps[:100]}...")
    
    # Validation checks
    print_separator("VALIDATION", "-", 60)
    issues = []
    
    # Check 1: Confidence not collapsed
    if result.confidence_score == 0.0:
        issues.append("❌ FAIL: Confidence collapsed to 0.00")
    else:
        print(f"  ✓ Confidence not collapsed: {result.confidence_score:.2f}")
    
    # Check 2: Claims were analyzed
    if not result.claims_analysis or len(result.claims_analysis) == 0:
        issues.append("❌ FAIL: No claims were analyzed")
    else:
        print(f"  ✓ Claims analyzed: {len(result.claims_analysis)} claims")
    
    # Check 3: Round 2 exists
    if result.round_2_output is None:
        issues.append("❌ FAIL: Round 2 did not run")
    else:
        print("  ✓ Round 2 completed")
    
    # Check 4: Improvement tracking
    if result.improvement_summary:
        if result.improvement_summary.improvement_level in ['SIGNIFICANT', 'SOME']:
            print(f"  ✓ Improvement detected: {result.improvement_summary.improvement_level}")
        else:
            print(f"  ⚠ No significant improvement: {result.improvement_summary.improvement_level}")
    
    if issues:
        for issue in issues:
            print(issue)
        print("\n  TEST RESULT: ISSUES FOUND")
    else:
        print("\n  TEST RESULT: PASSED ✓")
    
    print()
    return result


def main():
    """Run Phase 4 tests."""
    print_separator("PHASE 4 - MULTI-ROUND VERIFICATION TEST")
    print()
    print("Testing multi-round, claim-level reasoning with 3 queries:")
    print("  1. 'Hard work guarantees success'")
    print("  2. 'Is AI always reliable?'")
    print("  3. 'Is DSA useless?'")
    print()
    
    # Initialize pipeline
    print("Initializing MultiRoundPipeline...")
    pipeline = MultiRoundPipeline()
    print("✓ Pipeline ready")
    print()
    
    # Test queries
    queries = [
        "Hard work guarantees success",
        "Is AI always reliable?",
        "Is DSA useless?"
    ]
    
    results = []
    for i, query in enumerate(queries, 1):
        try:
            result = test_query(pipeline, query, i)
            results.append((query, result, None))
        except Exception as e:
            import traceback
            print(f"\n❌ ERROR running test {i}: {e}")
            traceback.print_exc()
            results.append((query, None, str(e)))
    
    # Final Summary
    print_separator("FINAL SUMMARY")
    print()
    
    for i, (query, result, error) in enumerate(results, 1):
        if error:
            print(f"  {i}. ❌ FAILED: {query[:40]}... - {error[:50]}")
        elif result:
            print(f"  {i}. ✓ PASSED: {query[:40]}... - Confidence: {result.confidence_score:.2f}")
        else:
            print(f"  {i}. ? UNKNOWN: {query[:40]}...")
    
    print()
    print_separator("TEST COMPLETE")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
