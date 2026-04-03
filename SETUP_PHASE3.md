# Phase 3 Setup Guide: Evidence-Driven Self-Improving System

This guide covers the Phase 3 enhancements that transform the Multi-Agent Truth Verifier into a grounded, evidence-driven system with computed confidence scores.

## Core Principle

> **STOP TRUSTING THE LLM** - LLMs are reasoning engines, NOT sources of truth.
> Truth must come from external data, structured validation, and computed signals.

## Phase 3 Architecture

### New Services

1. **Retrieval Service** (`app/services/retrieval_service.py`)
   - Provides REAL evidence from knowledge base and mock web search
   - Evidence is cited with sources and relevance scores
   - No LLM hallucination - only actual retrieved data

2. **Confidence Service** (`app/services/confidence_service.py`)
   - MATHEMATICAL confidence computation (no LLM)
   - Deterministic: same inputs = same output
   - Transparent signal breakdown

3. **Memory Service** (`app/services/memory_service.py`)
   - Persists query results to JSON storage
   - Retrieves similar past queries for context
   - Enables system learning over time

### Enhanced Pipeline Flow

```
Memory Retrieval → Generator → Critic (ENFORCED) → Evidence (GROUNDED) → Confidence (COMPUTED) → Judge → Memory Save
```

1. **Memory Retrieval**: Fetch context from similar past queries
2. **Generator**: Produce initial answer (with memory context)
3. **Critic (ENFORCED)**: Must find minimum 2 flaws or re-run with stronger prompt
4. **Evidence (GROUNDED)**: Uses retrieval service for real data, no hallucination
5. **Confidence (COMPUTED)**: Mathematical scoring from evidence signals
6. **Judge**: Synthesizes final answer using computed confidence
7. **Memory Save**: Persist result for future learning

## Running Phase 3

### 1. Run Validation Tests

```bash
python test_phase3.py
```

This validates:
- Retrieval service returns real evidence
- Confidence is computed mathematically
- Memory system persists and retrieves queries
- Critic enforcement is implemented

### 2. Add Knowledge Base Documents

Place `.txt`, `.json`, or `.md` files in the `knowledge_base/` directory.
The retrieval service will search these for evidence.

Sample documents are provided for:
- ChatGPT accuracy studies
- DSA industry relevance
- AI job market impact
- Recursion fundamentals

### 3. Run the API Server

```bash
# With API keys configured in .env
python -m app.main
```

### 4. Test with Adversarial Queries

Try these queries to validate the system:
- "Is ChatGPT always correct?"
- "Is DSA useless for developers?"
- "Will AI replace programmers?"

## Confidence Scoring Formula

```
base_score = 0.5 (neutral starting point)

Evidence Contribution:
  + supported_claims * 0.25
  - unsupported_claims * 0.20
  - conflicting_claims * 0.30
  + min(evidence_count, 5) * 0.10

Critic Penalty:
  - severity_penalty * flaw_count
  (low: -0.05, medium: -0.15, high: -0.30)

Agreement Bonus:
  + (alignment - 0.5) * 2 * 0.15 (if alignment > 0.5)
  - (0.5 - alignment) * 2 * 0.15 (if alignment < 0.5)

Other Penalties:
  - knowledge_gaps: -0.10
  - insufficient_evidence: -0.25

Final: clamp(base_score, 0.0, 1.0)
```

## API Response Structure (Phase 3)

```json
{
  "query": "Is ChatGPT always correct?",
  "final_answer": "...",
  "confidence_score": 0.72,
  "confidence_level": "high",
  "confidence_reason": "Strong evidence support (3 supported vs 1 unsupported claims); Multiple evidence sources retrieved (4)",
  "evidence_summary": {
    "supported_claims": ["..."],
    "unsupported_claims": ["..."],
    "conflicting_claims": [],
    "sources_used": ["Knowledge Base: chatgpt_accuracy.txt", "..."],
    "evidence_count": 4,
    "knowledge_gaps": "..."
  },
  "sources_used": ["Knowledge Base: chatgpt_accuracy.txt", "..."],
  "memory_hits": 2,
  "confidence_breakdown": {
    "evidence_contribution": 0.45,
    "critic_penalty": -0.15,
    "agreement_bonus": 0.06,
    "other_factors": {}
  },
  "agent_outputs": [...],
  "reasoning_trace": "..."
}
```

## Validation Criteria

Phase 3 is SUCCESSFUL if:

1. **Evidence is grounded**: Evidence agent uses retrieval service, cites sources
2. **Confidence is computed**: Score is mathematical, not LLM-generated opinion
3. **Critic is enforced**: Re-runs if fewer than 2 flaws found
4. **Memory is used**: Past queries inform current analysis
5. **No hallucination**: "INSUFFICIENT EVIDENCE" reported when data is lacking

Phase 3 FAILS if:

- Evidence sounds generic/ungrounded
- Confidence score is inconsistent with evidence
- Critic is too lenient (no enforcement)
- Memory is not persisting queries
- Sources are not cited in evidence

## Files Modified/Created in Phase 3

**New Files:**
- `app/services/retrieval_service.py` - Evidence retrieval
- `app/services/confidence_service.py` - Mathematical confidence
- `app/services/memory_service.py` - Query persistence
- `knowledge_base/*.txt` - Sample knowledge documents
- `test_phase3.py` - Validation test suite
- `SETUP_PHASE3.md` - This documentation

**Modified Files:**
- `app/agents/evidence_agent.py` - Uses retrieval service
- `app/agents/critic_agent.py` - Enforcement mode support
- `app/services/pipeline.py` - Full service integration
- `app/models/schemas.py` - New response fields

## Next Steps (Future Phases)

1. **Real Web Search**: Replace mock search with actual API (Google, Bing, etc.)
2. **Embedding Search**: Upgrade keyword search to semantic similarity
3. **SQLite Storage**: Replace JSON with database for memory
4. **Feedback Loop**: Allow users to rate answers for learning
5. **Source Quality Scoring**: Weight evidence by source credibility
