# Multi-Agent Truth Verifier

A production-quality Multi-Agent Truth Verifier system built with FastAPI and powered by LLMs. This system employs four specialized agents working in sequence to verify, challenge, and validate information through adversarial reasoning, grounded evidence, and computed confidence.

**Current Version: 3.0 (Phase 3 - Evidence-Driven Self-Improving System)**

## Overview

The Multi-Agent Truth Verifier is designed to prevent blind agreement and encourage critical analysis through a structured pipeline of independent, LLM-powered agents with **grounded evidence** and **computed confidence**:

1. **Generator Agent** - Produces initial answers with structured reasoning
2. **Critic Agent** - **AGGRESSIVELY** challenges assumptions and finds flaws (ENFORCED)
3. **Evidence Agent** - Validates claims using REAL data from retrieval service (NO hallucination)
4. **Judge Agent** - Synthesizes final answer using COMPUTED confidence scores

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
│   │   ├── llm_service.py         # Centralized LLM API integration
│   │   ├── pipeline.py            # Multi-agent pipeline orchestration
│   │   ├── retrieval_service.py   # Evidence retrieval (Phase 3)
│   │   ├── confidence_service.py  # Mathematical confidence (Phase 3)
│   │   └── memory_service.py      # Query persistence (Phase 3)
│   └── models/
│       ├── __init__.py
│       └── schemas.py             # Pydantic data models (enhanced Phase 3)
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
├── requirements.txt               # Includes openai & anthropic
├── README.md
├── SETUP_PHASE2.md               # LLM integration setup guide
├── SETUP_PHASE3.md               # Evidence-driven system guide (NEW)
├── test_pipeline.py              # Basic pipeline test
└── test_phase3.py                # Phase 3 validation tests (NEW)
```

## Architecture

### Agent Pipeline Flow (Phase 3 Enhanced)

```
User Query
    ↓
[Memory Retrieval] → Fetch context from similar past queries
    ↓
[Generator Agent] → LLM generates initial answer with memory context
    ↓
[Critic Agent] → LLM aggressively challenges (ENFORCED: min 2 flaws)
    ↓
[Evidence Agent] → Retrieval service provides GROUNDED evidence
    ↓
[Confidence Service] → MATHEMATICALLY computed score (no LLM)
    ↓
[Judge Agent] → LLM synthesizes using computed confidence
    ↓
[Memory Save] → Persist result for future learning
    ↓
Final Response (with evidence + computed confidence)
```

### LLM Integration Architecture

```
Agent → build_prompt() → LLM Service → OpenAI/Anthropic API
                              ↓
Agent ← process_response() ← LLM Service ← API Response
```

**Key Design:**
- NO agent calls LLM directly
- ALL calls go through centralized `LLMService`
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
- OpenAI API key OR Anthropic API key

- Python 3.10+
- pip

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

Edit `.env` and add your API key:

**For OpenAI (GPT-4):**
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-actual-api-key-here
```

**For Anthropic (Claude):**
```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key-here
```

See `SETUP_PHASE2.md` for detailed setup instructions.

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

#### Response Structure (Phase 3 Enhanced)

```json
{
  "query": "Is recursion always better than iteration?",
  "final_answer": "Final synthesized answer from Judge agent...",
  "confidence_score": 0.68,
  "confidence_level": "high",
  "confidence_reason": "Strong evidence support (3 supported vs 1 unsupported claims)...",
  "evidence_summary": {
    "supported_claims": ["Claim 1 with evidence..."],
    "unsupported_claims": ["Claim lacking evidence..."],
    "conflicting_claims": [],
    "sources_used": ["Knowledge Base: recursion_algorithms.md"],
    "evidence_count": 4,
    "knowledge_gaps": "Performance comparison data not available"
  },
  "sources_used": ["Knowledge Base: recursion_algorithms.md", "..."],
  "memory_hits": 2,
  "confidence_breakdown": {
    "evidence_contribution": 0.45,
    "critic_penalty": -0.15,
    "agreement_bonus": 0.06,
    "other_factors": {}
  },
  "agent_outputs": [
    {
      "agent": "generator",
      "output": "[GENERATOR] This is a placeholder response...",
      "reasoning": "Initial response generated...",
      "metadata": {}
    },
    {
      "agent": "critic",
      "output": "[CRITIC] Challenging the generator's response...",
      "reasoning": "Applied adversarial analysis...",
      "metadata": {"flaws_identified": 3, "severity": "medium"}
    },
    {
      "agent": "evidence",
      "output": "[EVIDENCE] Validating claims with retrieved data...",
      "reasoning": "Cross-referenced with knowledge base...",
      "metadata": {"supported_count": 3, "unsupported_count": 1, "sources_used": ["..."]}
    },
    {
      "agent": "judge",
      "output": "[JUDGE] After reviewing all agent outputs...",
      "reasoning": "Analyzed outputs from all agents...",
      "metadata": {}
    }
  ],
  "reasoning_trace": "Complete trace of all agent reasoning..."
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

### Phase 3 Accomplishments

- ✅ Retrieval service for grounded evidence (no LLM hallucination)
- ✅ Knowledge base with sample documents
- ✅ Mathematical confidence computation (deterministic, transparent)
- ✅ Memory system for learning from past queries
- ✅ Critic enforcement (re-runs if too lenient)
- ✅ Enhanced response schema with evidence and confidence breakdown
- ✅ Comprehensive test suite validating all requirements

### Future Phases

- **Phase 4**: Real web search integration (Google, Bing API)
- **Phase 5**: Embedding-based semantic search
- **Phase 6**: SQLite for memory storage
- **Phase 7**: User feedback loop for learning
- **Phase 8**: Source credibility scoring

## Configuration

Configuration is managed through `app/core/config.py` and can be overridden with environment variables:

- `APP_NAME` - Application name (default: "Multi-Agent Truth Verifier")
- `APP_VERSION` - Version number
- `DEBUG` - Debug mode (default: True)
- `HOST` - Server host (default: "0.0.0.0")
- `PORT` - Server port (default: 8000)
- `LOG_LEVEL` - Logging level (default: "INFO")

## Testing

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
