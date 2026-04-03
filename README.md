# Multi-Agent Truth Verifier

A production-quality Multi-Agent Truth Verifier system built with FastAPI and powered by LLMs. This system employs four specialized agents working in sequence to verify, challenge, and validate information through adversarial reasoning, grounded evidence, and computed confidence.

**Current Version: 4.0 (Phase 4 - Multi-Round Claim-Level Reasoning with Critical Fixes)**

## Overview

The Multi-Agent Truth Verifier is designed to prevent blind agreement and encourage critical analysis through a **multi-round, claim-level reasoning** pipeline with **grounded evidence** and **realistic confidence scoring**:

1. **Generator Agent** - Produces initial answers with structured reasoning (2 rounds)
2. **Critic Agent** - **AGGRESSIVELY** challenges assumptions and finds flaws (ENFORCED, 2 rounds)
3. **Evidence Agent** - Validates **individual claims** using REAL data from retrieval service (NO hallucination)
4. **Judge Agent** - Compares Round 1 vs Round 2 and computes REAL improvement metrics

## Key Features

### Phase 1-2 Features
- **LLM-Powered Reasoning** - Real intelligent agents using OpenAI or Anthropic
- **Enforced Disagreement** - Critic MUST attack, not agree
- **Strict Agent Separation** - Each agent has isolated responsibilities
- **Adversarial Design** - System creates debate, not consensus
- **Reasoning Transparency** - Complete trace of all agent decisions

### Phase 3 Features (NEW)
- **Evidence Grounding** - Evidence comes from retrieval service, not LLM hallucination
- **Computed Confidence** - Mathematical scoring (NOT LLM-generated opinion)
- **Critic Enforcement** - System re-runs critic if too lenient (minimum flaws required)
- **Memory System** - Persists queries for learning and context
- **Source Citation** - All evidence cites actual sources
- **Transparent Scoring** - Confidence breakdown shows exactly how score was computed

### Phase 4 Features (NEW - Current Release)
- **Multi-Round Reasoning** - System runs 2 rounds: think → critique → refine → re-evaluate
- **Claim-Level Evidence** - Individual claims extracted and verified independently (max 5 claims)
- **Evidence Consistency Check** - Compares Round 1 vs Round 2 evidence for conflicts/inconsistencies
- **Realistic Confidence Scoring** - Caps confidence at 0.70-0.85 based on evidence quality (NO more 0.98!)
- **Robust Retry + Fallback** - 5-model fallback chain with exponential backoff for API rate limits
- **Real Improvement Metrics** - Measures actual improvement: flaw reduction, support ratio, consistency
- **Smart Claim Filtering** - Removes trivial claims, merges duplicates, prioritizes factual/verifiable claims

## Project Structure

```
multi-agent-truth-verifier/
│
├── app/
│   ├── main.py                    # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # API endpoint definitions
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py              # Application configuration
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py          # Abstract base class with LLM integration
│   │   ├── generator_agent.py     # LLM-powered initial answer generation
│   │   ├── critic_agent.py        # LLM-powered adversarial critique (enforced)
│   │   ├── evidence_agent.py      # Grounded evidence validation (retrieval-based)
│   │   └── judge_agent.py         # LLM-powered synthesis with computed confidence
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_service.py         # Centralized LLM (5-model fallback, Phase 4)
│   │   ├── pipeline.py            # Multi-round orchestration (Phase 4)
│   │   ├── retrieval_service.py   # Evidence retrieval (Phase 3)
│   │   ├── confidence_service.py  # Confidence scoring + caps (Phase 4)
│   │   ├── claim_extractor.py     # Claim filtering (Phase 4)
│   │   └── memory_service.py      # Query persistence (Phase 3)
│   └── models/
│       ├── __init__.py
│       └── schemas.py             # Pydantic models (Phase 4 enhanced)
│
├── knowledge_base/                # Evidence documents (Phase 3)
│   ├── chatgpt_accuracy.txt
│   ├── dsa_industry_relevance.txt
│   ├── ai_programmer_replacement.txt
│   └── recursion_algorithms.md
│
├── tests/
│   └── __init__.py
│
├── .env.example                   # Environment variable template
├── .gitignore
├── requirements.txt               # Includes groq SDK
├── README.md
├── SETUP_PHASE2.md               # LLM integration setup guide
├── SETUP_PHASE3.md               # Evidence-driven system guide
├── test_pipeline.py              # Basic pipeline test
├── test_phase3.py                # Phase 3 validation tests
└── test_fixes.py                 # Phase 4 validation tests (NEW)
```

## Architecture

### Agent Pipeline Flow (Phase 4 Multi-Round Enhanced)

```
User Query
    ↓
[Claim Extraction] → Extract 5-10 important claims (filtered, deduplicated)
    ↓
╔════════════════ ROUND 1 ════════════════╗
║ [Generator Agent] → LLM generates answer ║
║         ↓                                 ║
║ [Critic Agent] → LLM challenges (min 2   ║
║                  flaws, ENFORCED)         ║
║         ↓                                 ║
║ [Evidence Agent] → Validates each claim  ║
║                    individually           ║
╚══════════════════════════════════════════╝
    ↓
╔════════════════ ROUND 2 ════════════════╗
║ [Generator Agent] → LLM refines answer   ║
║                     using R1 critique     ║
║         ↓                                 ║
║ [Critic Agent] → Follow-up critique      ║
║         ↓                                 ║
║ [Evidence Agent] → Re-validates claims   ║
╚══════════════════════════════════════════╝
    ↓
[Evidence Consistency Check] → Compare R1 vs R2 evidence for conflicts
    ↓
[Confidence Service] → Apply quality-based confidence caps (0.70-0.85)
    ↓
[Judge Agent] → Compare R1 vs R2, compute REAL improvement metrics
    ↓
Final Response (with multi-round trace + improvement score)
```

### LLM Integration Architecture (Phase 4 Enhanced)

```
Agent → build_prompt() → LLM Service → Groq API (5-model fallback)
                               ↓
                         [Rate Limit?]
                               ↓
                      Exponential Backoff
                      (1s → 2s → 4s → 8s → 30s)
                               ↓
                      Try Next Model in Chain:
                      1. llama-3.3-70b-versatile (primary)
                      2. llama-3.1-8b-instant (fast)
                      3. gemma2-9b-it (Google)
                      4. llama-guard-3-8b (safety)
                      5. llama3-8b-8192 (legacy)
                               ↓
Agent ← process_response() ← LLM Service ← API Response
```

**Key Design:**
- NO agent calls LLM directly
- ALL calls go through centralized `LLMService`
- Automatic retry with exponential backoff (max 3 retries per model)
- Model fallback chain to maximize throughput
- Daily quota exhaustion detection (skips exhausted models for 5 minutes)
- Each agent builds its own specialized prompts
- Strict prompt engineering for adversarial behavior

### Design Principles

- **Separation of Concerns** - Each component has a single, well-defined responsibility
- **Explicit Over Implicit** - All agent interactions are explicit and traceable
- **No Mixing of Logic** - Business logic stays in agents, orchestration in pipeline, HTTP in routes
- **Type Safety** - Full type hints and Pydantic validation throughout
- **Adversarial by Design** - Critic MUST disagree, not validate

## Installation

### Prerequisites

- Python 3.10+
- Groq API key (free tier: 100K tokens/day per model)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd multi-agent-truth-verifier
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. **Configure API Keys** (IMPORTANT):

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```bash
GROQ_API_KEY=gsk-your-actual-groq-api-key-here
```

**Getting a Groq API Key:**
1. Visit https://console.groq.com
2. Sign up for a free account
3. Navigate to API Keys section
4. Create a new API key
5. Copy and paste into `.env` file

## Running the Application

### Start the Server

```bash
python -m app.main
```

Or using uvicorn directly:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000`

### Access the API

- **API Documentation (Swagger)**: http://localhost:8000/docs
- **Alternative Documentation (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/v1/health

## API Usage

### Main Endpoint: `/api/v1/verify`

**POST** request to verify a query through the multi-agent pipeline

#### Request Body

```json
{
  "query": "Is recursion always better than iteration?"
}
```

#### Response Structure (Phase 4 Multi-Round Enhanced)

```json
{
  "query": "2 + 2 = 5",
  "final_answer": "The statement '2 + 2 = 5' is mathematically incorrect...",
  "confidence_score": 0.70,
  "confidence_level": "high",
  "confidence_reason": "Evidence-based: 4 claims verified, 3 supported...",
  
  "round1": {
    "generator_response": "Initial answer from Round 1...",
    "critique": {
      "flaws": ["Flaw 1...", "Flaw 2..."],
      "severity": "medium",
      "confidence_penalty": -0.15
    },
    "evidence": {
      "supported_claims": ["Claim 1 with evidence..."],
      "unsupported_claims": ["Claim lacking evidence..."],
      "conflicting_claims": [],
      "sources_used": ["Knowledge Base: math_basics.txt"]
    }
  },
  
  "round2": {
    "generator_response": "Refined answer from Round 2...",
    "critique": {
      "flaws": ["Remaining flaw..."],
      "severity": "low",
      "confidence_penalty": -0.08
    },
    "evidence": {
      "supported_claims": ["Updated claim 1..."],
      "unsupported_claims": [],
      "conflicting_claims": [],
      "sources_used": ["Knowledge Base: math_basics.txt"]
    }
  },
  
  "improvement_summary": {
    "r1_flaws": 3,
    "r2_flaws": 1,
    "flaw_reduction": 0.67,
    "r1_unsupported_claims": 2,
    "r2_unsupported_claims": 0,
    "unsupported_reduction": 1.0,
    "r1_supported_ratio": 0.50,
    "r2_supported_ratio": 1.0,
    "support_improvement": 0.50,
    "evidence_consistency_score": 1.0,
    "real_improvement_score": 0.76,
    "improvement_level": "SIGNIFICANT"
  },
  
  "confidence_breakdown": {
    "evidence_contribution": 0.55,
    "critic_penalty": -0.08,
    "consistency_bonus": 0.10,
    "confidence_cap_applied": "0.86 → 0.70 (moderate evidence quality)"
  },
  
  "sources_used": ["Knowledge Base: math_basics.txt"],
  "memory_hits": 0,
  "agent_outputs": [...]
}
```

### Example with cURL

```bash
curl -X POST "http://localhost:8000/api/v1/verify" \
  -H "Content-Type: application/json" \
  -d '{"query": "Is the Earth flat?"}'
```

## Development

### Phase Status

- **Phase 1** ✅ Complete - Project structure, FastAPI, base agent architecture
- **Phase 2** ✅ Complete - LLM integration (OpenAI/Anthropic), adversarial prompts
- **Phase 3** ✅ Complete - Evidence-driven system with computed confidence
- **Phase 4** ✅ Complete - Multi-round claim-level reasoning with critical fixes

### Phase 4 Accomplishments (5 Critical Fixes)

**Fix 1: Smart Claim Filtering**
- Reduces extracted claims from 17-25 → 5 max (80% fewer API calls)
- Removes trivial claims (definitions, questions, filler phrases)
- Merges similar claims using Jaccard similarity (60% threshold)
- Prioritizes factual, verifiable, impactful claims

**Fix 2: Realistic Confidence Scoring**
- Caps confidence at 0.70-0.85 based on evidence quality (NO more unrealistic 0.98 scores!)
- Weak evidence (< 30% supported): max 0.70
- Moderate evidence (30-60%): max 0.80
- Good evidence with flaws: max 0.85
- Good evidence with inconsistencies: max 0.82

**Fix 3: Robust Retry + Multi-Model Fallback**
- 5-model fallback chain to prevent API failures
- Exponential backoff: 1s → 2s → 4s → 8s → 30s (max 3 retries per model)
- Detects daily quota exhaustion vs transient rate limits
- Model rotation to maximize throughput:
  1. llama-3.3-70b-versatile (best quality, 100K TPD)
  2. llama-3.1-8b-instant (fast, 500K TPD)
  3. gemma2-9b-it (Google, 100K TPD)
  4. llama-guard-3-8b (safety-focused, 100K TPD)
  5. llama3-8b-8192 (legacy, 100K TPD)

**Fix 4: Evidence Consistency Check**
- Compares Round 1 vs Round 2 evidence for same/similar claims
- Detects conflicts (SUPPORTED ↔ UNSUPPORTED, SUPPORTED ↔ CONFLICTING)
- Applies consistency penalty (max -0.25) to confidence score
- Uses claim matching with Jaccard similarity (50% threshold)

**Fix 5: Real Improvement Metrics**
- Measures actual improvement between rounds (NOT just "looks better"):
  - Flaw reduction (30% weight)
  - Support ratio improvement (30% weight)
  - Unsupported claim reduction (20% weight)
  - Evidence consistency (20% weight)
- Classifies improvement level: SIGNIFICANT / SOME / NONE / REGRESSION
- Returns improvement score (0.0-1.0)

### Phase 3 Accomplishments

- ✅ Retrieval service for grounded evidence (no LLM hallucination)
- ✅ Knowledge base with sample documents
- ✅ Mathematical confidence computation (deterministic, transparent)
- ✅ Memory system for learning from past queries
- ✅ Critic enforcement (re-runs if too lenient)
- ✅ Enhanced response schema with evidence and confidence breakdown
- ✅ Comprehensive test suite validating all requirements

### Future Phases

- **Phase 5**: Real web search integration (Google, Bing API)
- **Phase 6**: Embedding-based semantic search
- **Phase 7**: SQLite for memory storage
- **Phase 8**: User feedback loop for learning
- **Phase 9**: Source credibility scoring

## Configuration

Configuration is managed through `app/core/config.py` and can be overridden with environment variables:

- `APP_NAME` - Application name (default: "Multi-Agent Truth Verifier")
- `APP_VERSION` - Version number
- `DEBUG` - Debug mode (default: True)
- `HOST` - Server host (default: "0.0.0.0")
- `PORT` - Server port (default: 8000)
- `LOG_LEVEL` - Logging level (default: "INFO")

## Testing

### Run Phase 4 Validation Tests

```bash
python test_fixes.py
```

This validates all 5 critical fixes:
- Claim filtering (max 5 claims)
- Confidence capping (0.70-0.85 range)
- Retry/fallback (5-model chain)
- Evidence consistency check
- Real improvement metrics

### Run Phase 3 Validation Tests

```bash
python test_phase3.py
```

This validates:
- Retrieval service returns real evidence
- Confidence is computed mathematically (not LLM-generated)
- Memory system persists and retrieves queries
- Critic enforcement is implemented

### Run Basic Pipeline Test

```bash
python test_pipeline.py
```

### Run Full Test Suite

```bash
# When pytest tests are implemented
pytest tests/
```

## Contributing

This project follows strict architectural principles:

1. **Never mix agent logic** - Keep agents completely isolated
2. **Always commit after major steps** - Maintain clear git history
3. **Use type hints everywhere** - Ensure type safety
4. **Document all functions** - Include docstrings with Args/Returns
5. **Keep it modular** - Follow single responsibility principle

## License

[Specify your license here]

## Contact

[Your contact information]
