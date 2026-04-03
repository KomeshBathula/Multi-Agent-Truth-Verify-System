# Multi-Agent Truth Verifier

A production-quality Multi-Agent Truth Verifier system built with FastAPI. This system employs four specialized agents working in sequence to verify, challenge, and validate information with complete reasoning transparency.

## Overview

The Multi-Agent Truth Verifier is designed to prevent blind agreement and encourage critical analysis through a structured pipeline of independent agents:

1. **Generator Agent** - Produces initial answers to user queries
2. **Critic Agent** - Challenges assumptions and identifies flaws
3. **Evidence Agent** - Validates claims with supporting/contradicting evidence
4. **Judge Agent** - Synthesizes final answer with confidence score

## Key Features

- **Strict Agent Separation** - Each agent has isolated responsibilities
- **Disagreement Encouraged** - Critic agent actively challenges the Generator
- **Reasoning Transparency** - Complete trace of all agent decisions
- **Confidence Scoring** - Final answer includes confidence level (0.0-1.0)
- **Modular Architecture** - Clean separation of concerns for scalability
- **Production-Ready** - Built with FastAPI, Pydantic, and best practices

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
│   │   ├── base_agent.py          # Abstract base class for all agents
│   │   ├── generator_agent.py     # Generator agent implementation
│   │   ├── critic_agent.py        # Critic agent implementation
│   │   ├── evidence_agent.py      # Evidence agent implementation
│   │   └── judge_agent.py         # Judge agent implementation
│   ├── services/
│   │   ├── __init__.py
│   │   └── pipeline.py            # Multi-agent pipeline orchestration
│   └── models/
│       ├── __init__.py
│       └── schemas.py             # Pydantic data models
│
├── tests/
│   └── __init__.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Architecture

### Agent Pipeline Flow

```
User Query
    ↓
[Generator Agent] → Produces initial answer
    ↓
[Critic Agent] → Challenges and finds flaws
    ↓
[Evidence Agent] → Validates claims with evidence
    ↓
[Judge Agent] → Synthesizes final answer + confidence
    ↓
Final Response
```

### Design Principles

- **Separation of Concerns** - Each component has a single, well-defined responsibility
- **Explicit Over Implicit** - All agent interactions are explicit and traceable
- **No Mixing of Logic** - Business logic stays in agents, orchestration in pipeline, HTTP in routes
- **Type Safety** - Full type hints and Pydantic validation throughout

## Installation

### Prerequisites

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

**POST** request to verify a query

#### Request Body

```json
{
  "query": "What is the capital of France?"
}
```

#### Response

```json
{
  "query": "What is the capital of France?",
  "final_answer": "[JUDGE] Final synthesized answer...",
  "confidence_score": 0.65,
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
      "metadata": {}
    },
    {
      "agent": "evidence",
      "output": "[EVIDENCE] Validating claims...",
      "reasoning": "Cross-referenced claims...",
      "metadata": {}
    },
    {
      "agent": "judge",
      "output": "[JUDGE] After reviewing all agent outputs...",
      "reasoning": "Analyzed outputs from all agents...",
      "metadata": {"confidence_score": 0.65}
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

### Phase 1 Status (Current)

Phase 1 focuses on establishing the foundation:

- ✅ Project structure setup
- ✅ Git initialization with proper commit discipline
- ✅ FastAPI application with proper routing
- ✅ Base agent architecture (abstract base class)
- ✅ All four specialized agents (with placeholder logic)
- ✅ Pipeline service for orchestration
- ✅ Clean data models with Pydantic
- ✅ API integration and documentation

**Current Behavior**: All agents return placeholder/mock responses to demonstrate the pipeline flow.

### Future Phases

- **Phase 2**: Implement actual LLM integration (OpenAI, Anthropic, etc.)
- **Phase 3**: Add evidence gathering from external sources
- **Phase 4**: Advanced reasoning and confidence scoring
- **Phase 5**: Persistent storage and caching
- **Phase 6**: Testing, monitoring, and production deployment

## Configuration

Configuration is managed through `app/core/config.py` and can be overridden with environment variables:

- `APP_NAME` - Application name (default: "Multi-Agent Truth Verifier")
- `APP_VERSION` - Version number
- `DEBUG` - Debug mode (default: True)
- `HOST` - Server host (default: "0.0.0.0")
- `PORT` - Server port (default: 8000)
- `LOG_LEVEL` - Logging level (default: "INFO")

## Testing

```bash
# Run tests (when implemented)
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
