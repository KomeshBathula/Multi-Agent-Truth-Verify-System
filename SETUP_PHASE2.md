# Phase 2 Setup Guide - LLM Integration

This guide will help you set up and test the Multi-Agent Truth Verifier with real LLM integration.

## Prerequisites

- Python 3.10+
- OpenAI API key OR Anthropic API key
- Virtual environment activated

## Installation Steps

### 1. Install Updated Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `openai` - OpenAI API client
- `anthropic` - Anthropic API client

### 2. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

**For OpenAI:**
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-actual-api-key-here
```

**For Anthropic (Claude):**
```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key-here
```

### 3. Verify Configuration

The system will automatically detect your configuration from the `.env` file.

## Running the System

### Option 1: Test Without Starting Server

Use the test script to verify the pipeline works:

```bash
python test_pipeline.py
```

This will execute a sample query through all four agents and display the results.

### Option 2: Start the API Server

```bash
python -m app.main
```

The server will start on `http://localhost:8000`

### Option 3: Test with API Endpoint

Once the server is running, you can test with curl:

```bash
curl -X POST "http://localhost:8000/api/v1/verify" \
  -H "Content-Type: application/json" \
  -d '{"query": "Is recursion always better than iteration?"}'
```

Or visit the interactive API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing with Adversarial Queries

The system is designed to create disagreement and debate. Test with these queries to see the agents in action:

### Test Query 1: Technical Debate
```json
{
  "query": "Is recursion always better than iteration?"
}
```

**Expected behavior:**
- Generator: Gives an initial position
- Critic: Attacks with counterexamples (stack overflow, performance)
- Evidence: Validates claims from both sides
- Judge: Provides balanced answer with confidence score

### Test Query 2: Career Question
```json
{
  "query": "Will AI replace software engineers?"
}
```

**Expected behavior:**
- Generator: Takes a stance
- Critic: Challenges with nuance and edge cases
- Evidence: Looks at historical precedents and facts
- Judge: Synthesizes considering all perspectives

### Test Query 3: Learning Path
```json
{
  "query": "Is DSA necessary for web developers?"
}
```

**Expected behavior:**
- Generator: Makes a claim
- Critic: Points out missing context and scenarios
- Evidence: Evaluates based on industry practices
- Judge: Gives context-dependent answer

## What to Look For

### Signs of SUCCESS:

1. **Disagreement**: Critic actively challenges Generator
2. **Nuance**: Judge doesn't just repeat Generator
3. **Evidence-based**: Evidence agent validates both sides
4. **Honest Confidence**: Confidence scores reflect uncertainty
5. **Corrections**: Judge corrects Generator when wrong

### Signs of FAILURE:

1. **Bland Agreement**: All agents agree too easily
2. **Generic Responses**: Agents sound the same
3. **Overconfidence**: High confidence on debatable topics
4. **Ignored Criticism**: Judge ignores valid Critic points

## Monitoring Execution

The pipeline provides detailed logging at each step:

```
================================================================================
STEP 1: GENERATOR AGENT - Producing initial answer
================================================================================
✓ Generator completed
  Answer preview: [First 150 characters of answer]
  
================================================================================
STEP 2: CRITIC AGENT - Challenging the Generator
================================================================================
✓ Critic completed
  Flaws identified: 3
  Critique preview: [First 150 characters]

... and so on for Evidence and Judge
```

## API Response Structure

The `/verify` endpoint returns:

```json
{
  "query": "Your question",
  "final_answer": "Judge's synthesized answer",
  "confidence_score": 0.65,
  "agent_outputs": [
    {
      "agent": "generator",
      "output": "Generator's answer",
      "reasoning": "Generator's reasoning",
      "metadata": {...}
    },
    {
      "agent": "critic",
      "output": "Critic's summary",
      "reasoning": "Full critique",
      "metadata": {
        "flaws_identified": 3,
        "critical_flaws": 1,
        ...
      }
    },
    {
      "agent": "evidence",
      "output": "Evidence summary",
      "reasoning": "Full analysis",
      "metadata": {
        "well_supported_claims": 2,
        "unsupported_claims": 1,
        ...
      }
    },
    {
      "agent": "judge",
      "output": "Final answer",
      "reasoning": "Complete judgment",
      "metadata": {
        "confidence_score": 0.65,
        "generator_corrected": true,
        ...
      }
    }
  ],
  "reasoning_trace": "Complete multi-agent reasoning trace"
}
```

## Troubleshooting

### Issue: "API key not found"
- Verify `.env` file exists
- Check API key is correctly set
- Ensure no extra spaces in `.env`

### Issue: "Import errors"
- Run `pip install -r requirements.txt` again
- Verify virtual environment is activated

### Issue: "Agents agree too much"
- This is a prompt engineering issue
- The Critic prompts are designed to be aggressive
- If this happens consistently, the LLM might need stronger instructions

### Issue: "Slow responses"
- LLM calls take time (especially GPT-4)
- Each agent makes one LLM call
- Total time: 4 × (LLM response time)
- Consider using faster models for testing (gpt-3.5-turbo)

## Cost Considerations

Each verification makes **4 LLM API calls**:
1. Generator
2. Critic
3. Evidence
4. Judge

**Cost estimate (using GPT-4):**
- Per query: ~$0.10 - $0.20 (depending on response length)
- Consider using GPT-3.5-turbo for testing: ~$0.01 - $0.02 per query

To use a different model, set in `.env`:
```bash
LLM_MODEL=gpt-3.5-turbo
```

## Next Steps

After successful testing:
1. Try your own queries
2. Monitor disagreement levels
3. Check confidence scores match reality
4. Verify Judge corrects Generator when appropriate
5. Experiment with different LLM providers/models

## Support

If you encounter issues:
1. Check logs for detailed error messages
2. Verify API keys are valid
3. Ensure dependencies are installed
4. Check network connectivity

---

**Phase 2 is complete!** The system now uses real LLM-powered agents with adversarial reasoning.
