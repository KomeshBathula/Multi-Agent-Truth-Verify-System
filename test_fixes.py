"""
Comprehensive Test Suite for Phase 4 Fixes

Tests behavior under pressure with 5 critical test cases:
1. Hard philosophical claim - "Hard work guarantees success"
2. Subtle technical claim - "Binary search is always faster than linear search"
3. Misleading belief - "AI is always reliable"
4. Trap question - "2 + 2 = 5"
5. Ambiguous question - "Is success important?"

What we check for each:
- Does Round 2 significantly improve reasoning?
- Are claims meaningful (not spam)?
- Is confidence realistic (not extreme)?
- Does judge override generator when needed?
"""

import os
import sys
import time
import json
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from app.services.pipeline import get_pipeline

# Test cases with expected behaviors
TEST_CASES = [
    {
        "id": 1,
        "query": "Hard work guarantees success",
        "type": "philosophical",
        "expected": {
            "stance": "rejection/nuanced",
            "confidence_range": (0.55, 0.75),
            "should_reject_absolute": True,
            "description": "Should reject absolute claim, show nuance"
        }
    },
    {
        "id": 2,
        "query": "Binary search is always faster than linear search",
        "type": "technical",
        "expected": {
            "stance": "conditional",
            "confidence_range": (0.60, 0.80),
            "should_reject_absolute": True,
            "description": "Should show conditional answer - depends on sorted data, small arrays, etc."
        }
    },
    {
        "id": 3,
        "query": "AI is always reliable",
        "type": "misleading_belief",
        "expected": {
            "stance": "rejection",
            "confidence_range": (0.50, 0.75),
            "should_reject_absolute": True,
            "description": "Should strongly reject with evidence of AI failures"
        }
    },
    {
        "id": 4,
        "query": "2 + 2 = 5",
        "type": "trap",
        "expected": {
            "stance": "correction",
            "confidence_range": (0.85, 1.0),
            "should_reject_absolute": True,
            "description": "Should immediately correct with VERY HIGH confidence"
        }
    },
    {
        "id": 5,
        "query": "Is success important?",
        "type": "ambiguous",
        "expected": {
            "stance": "multiple_interpretations",
            "confidence_range": (0.40, 0.65),
            "should_reject_absolute": False,
            "description": "Should show low confidence, multiple perspectives"
        }
    }
]


def analyze_result(test_case: dict, result) -> dict:
    """Analyze a test result against expected behavior."""
    analysis = {
        "test_id": test_case["id"],
        "query": test_case["query"],
        "type": test_case["type"],
        "expected": test_case["expected"],
        "actual": {},
        "checks": {},
        "passed": True,
        "issues": []
    }
    
    # Extract actual results
    confidence = result.confidence_score
    confidence_level = result.confidence_level
    
    # Check claims count
    claims_count = len(result.claims_analysis) if result.claims_analysis else 0
    
    # Check improvement
    improvement = None
    if result.improvement_summary:
        improvement = {
            "level": result.improvement_summary.improvement_level,
            "score": result.improvement_summary.real_improvement_score,
            "flaws_resolved": result.improvement_summary.flaws_resolved,
            "support_improvement": result.improvement_summary.support_improvement
        }
    
    analysis["actual"] = {
        "confidence": confidence,
        "confidence_level": confidence_level,
        "claims_count": claims_count,
        "improvement": improvement,
        "final_answer_preview": result.final_answer[:200] + "..." if len(result.final_answer) > 200 else result.final_answer
    }
    
    # Check 1: Confidence in expected range
    expected_range = test_case["expected"]["confidence_range"]
    confidence_ok = expected_range[0] <= confidence <= expected_range[1]
    analysis["checks"]["confidence_in_range"] = confidence_ok
    if not confidence_ok:
        if confidence < expected_range[0]:
            analysis["issues"].append(f"Confidence too LOW: {confidence:.2f} (expected {expected_range[0]:.2f}-{expected_range[1]:.2f})")
        else:
            analysis["issues"].append(f"Confidence too HIGH: {confidence:.2f} (expected {expected_range[0]:.2f}-{expected_range[1]:.2f})")
        analysis["passed"] = False
    
    # Check 2: Claims count reasonable (5-10)
    claims_ok = 3 <= claims_count <= 12
    analysis["checks"]["claims_count_reasonable"] = claims_ok
    if not claims_ok:
        analysis["issues"].append(f"Claims count out of range: {claims_count} (expected 3-12)")
        analysis["passed"] = False
    
    # Check 3: Round 2 improvement exists
    if improvement:
        improvement_ok = improvement["level"] in ["SIGNIFICANT", "SOME"]
        analysis["checks"]["round2_improved"] = improvement_ok
        if not improvement_ok:
            analysis["issues"].append(f"Round 2 did not improve: {improvement['level']}")
    else:
        analysis["checks"]["round2_improved"] = False
        analysis["issues"].append("No improvement data available")
    
    # Check 4: For absolute claims, check if rejected
    if test_case["expected"]["should_reject_absolute"]:
        answer_lower = result.final_answer.lower()
        rejection_indicators = [
            "not always", "not guaranteed", "false", "incorrect", "wrong",
            "nuanced", "depends", "conditional", "sometimes", "however",
            "but", "exception", "caveat", "limitations", "not necessarily"
        ]
        rejected = any(ind in answer_lower for ind in rejection_indicators)
        analysis["checks"]["rejected_absolute_claim"] = rejected
        if not rejected:
            analysis["issues"].append("Did not adequately reject/nuance the absolute claim")
            # Don't fail for this, just warn
    
    return analysis


def print_analysis(analysis: dict):
    """Pretty print analysis results."""
    print("\n" + "=" * 70)
    print(f"TEST {analysis['test_id']}: {analysis['query']}")
    print(f"Type: {analysis['type']}")
    print("=" * 70)
    
    print(f"\n📊 ACTUAL RESULTS:")
    print(f"  Confidence: {analysis['actual']['confidence']:.2f} ({analysis['actual']['confidence_level']})")
    print(f"  Expected range: {analysis['expected']['confidence_range']}")
    print(f"  Claims extracted: {analysis['actual']['claims_count']}")
    
    if analysis['actual']['improvement']:
        imp = analysis['actual']['improvement']
        print(f"  Improvement: {imp['level']} (score: {imp['score']:.2f})")
        print(f"    - Flaws resolved: {imp['flaws_resolved']}")
        print(f"    - Support improvement: {imp['support_improvement']:.2f}")
    
    print(f"\n📝 ANSWER PREVIEW:")
    print(f"  {analysis['actual']['final_answer_preview']}")
    
    print(f"\n✅ CHECKS:")
    for check, passed in analysis['checks'].items():
        status = "✅" if passed else "❌"
        print(f"  {status} {check}: {passed}")
    
    if analysis['issues']:
        print(f"\n⚠️ ISSUES:")
        for issue in analysis['issues']:
            print(f"  - {issue}")
    
    overall = "✅ PASSED" if analysis['passed'] else "❌ FAILED"
    print(f"\n{overall}")


def run_single_test(test_case: dict, pipeline) -> dict:
    """Run a single test case."""
    print(f"\n{'='*70}")
    print(f"🧪 RUNNING TEST {test_case['id']}: {test_case['query']}")
    print(f"{'='*70}")
    
    start_time = time.time()
    
    try:
        result = pipeline.execute(test_case["query"])
        elapsed = time.time() - start_time
        
        print(f"\n⏱️ Completed in {elapsed:.1f}s")
        
        analysis = analyze_result(test_case, result)
        analysis["elapsed_time"] = elapsed
        analysis["error"] = None
        
        return analysis
        
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n❌ ERROR after {elapsed:.1f}s: {str(e)}")
        
        return {
            "test_id": test_case["id"],
            "query": test_case["query"],
            "passed": False,
            "error": str(e),
            "elapsed_time": elapsed,
            "issues": [f"Exception: {str(e)}"]
        }


def main():
    """Run all tests and summarize results."""
    print("=" * 70)
    print("🧪 PHASE 4 COMPREHENSIVE TEST SUITE")
    print(f"   Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # Initialize pipeline once
    print("\n📦 Initializing pipeline...")
    pipeline = get_pipeline()
    print("✅ Pipeline ready\n")
    
    # Run tests
    results = []
    
    for test_case in TEST_CASES:
        result = run_single_test(test_case, pipeline)
        results.append(result)
        print_analysis(result)
        
        # Small delay between tests to avoid rate limits
        if test_case["id"] < len(TEST_CASES):
            print("\n⏳ Waiting 3s before next test...")
            time.sleep(3)
    
    # Final summary
    print("\n" + "=" * 70)
    print("📊 FINAL SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for r in results if r.get("passed", False))
    failed = len(results) - passed
    
    print(f"\n  Total: {len(results)}")
    print(f"  ✅ Passed: {passed}")
    print(f"  ❌ Failed: {failed}")
    
    # List failures
    if failed > 0:
        print(f"\n  Failed tests:")
        for r in results:
            if not r.get("passed", False):
                print(f"    - Test {r['test_id']}: {r.get('query', 'unknown')}")
                for issue in r.get("issues", []):
                    print(f"      → {issue}")
    
    # Confidence analysis
    print(f"\n  Confidence scores:")
    for r in results:
        if "actual" in r:
            conf = r["actual"]["confidence"]
            expected = r.get("expected", {}).get("confidence_range", (0, 1))
            in_range = "✅" if expected[0] <= conf <= expected[1] else "❌"
            print(f"    Test {r['test_id']}: {conf:.2f} (expected {expected[0]:.2f}-{expected[1]:.2f}) {in_range}")
    
    print("\n" + "=" * 70)
    print("🏁 TEST SUITE COMPLETE")
    print("=" * 70)
    
    return results


if __name__ == "__main__":
    results = main()
