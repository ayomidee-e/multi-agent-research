# Multi-Agent Research Assistant

## Overview

This is a research and report generation tool that uses four AI agents working in sequence. You give it a topic, the agents break it down, gather information, check for accuracy, and write a final report. It demonstrates agent orchestration patterns—how to structure multiple AI agents to work together with proper handoffs and context passing, not just chaining API calls.

The project has two versions:


A simple synchronous version for learning the core logic
A production-pattern version with job tracking and background task execution


Built with Python (FastAPI backend, Streamlit frontend), OpenAI's GPT-4 API, and designed to be interview-ready with clear architecture and explanations.

## Architecture
### System Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                       │
│  - User enters topic                                        │
│  - Polls job status every 2 seconds                         │
│  - Displays agent outputs as they complete                  │
└─────────────────────────┬───────────────────────────────────┘
                          │
                 POST /research {topic}
                 GET /research/{job_id}
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   FastAPI Backend                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Job Manager (UUID-based tracking)                   │   │
│  └──────────────────────────────────────────────────────┘   │
│                        │                                    │
│            ┌───────────┴───────────┐                        │
│            │                       │                        │
│    ┌───────▼────────┐   ┌──────────▼────────┐               │
│    │ Request Handler│   │ Background Task   │               │
│    │ (synchronous)  │   │ (async execution) │               │
│    └────────────────┘   └──────────┬────────┘               │
│                                   │                         │
│                         ┌─────────▼──────────┐              │
│                         │  Agent Pipeline    │              │
│                         │                    │              │
│                         │ 1. Planner Agent   │              │
│                         │ 2. Searcher Agent  │              │
│                         │ 3. Critic Agent    │              │
│                         │ 4. Writer Agent    │              │
│                         │                    │              │
│                         │ (each feeds next)  │              │
│                         └────────┬───────────┘              │
│                                  │                          │
│                        ┌──────────▼────────-┐               │
│                        │ OpenAI API Calls   │               │
│                        │ (gpt-4)            │               │
│                        └────────────────────┘               │
└─────────────────────────────────────────────────────────────┘
```

## Key Design Decisions

### 1. Job-Based Architecture
- Each research is a separate job with UUID
- Status tracked in memory (can add DB later on)
- Allows multiple concurrent researches
- Frontend polls for updates

### 2. Background Task Execution
- Request returns immediately with job_id
- Actual work happens in background thread
- Frontend polls `GET /research/{job_id}` every 2 seconds

### 3. Agent Context Passing
- Each agent gets the output of the previous one
- Creates a chain of reasoning
- Example:
  - Planner gives angles
  - Searcher uses angles as research guide
  - Critic reviews Searcher's output for gaps
  - Writer uses both Searcher and Critic outputs

### 4. No State Between Agents
- Each agent is stateless (apart from its prompt)
- All context passed as text
- Makes it easy to add/remove agents
- Makes it reproducible

## Scaling Considerations

### Current (Development)
- Single FastAPI process
- In-memory job storage
- 2-second poll interval

### For Production
- Add PostgreSQL for job persistence
- Use Celery + Redis for distributed tasks
- Switch to WebSocket for real-time updates
- Add authentication (API keys for users)
- Cache agent outputs
- Rate limit to prevent abuse

### Current Code Can Handle
- Single digit concurrent researches
- ~30 minute max runtime (API timeouts)
- Minimal resource usage (<100MB)

## Testing

### Manual Testing
1. Try simple topics first ("what is blockchain")
2. Try complex topics ("recent advances in CRISPR gene therapy")
3. Check that each agent output builds on the previous

### Load Testing (add to agents_backend.py)
```python
import concurrent.futures

def test_concurrent():
    topics = ["AI", "climate", "space exploration"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(run_research_pipeline, i, t) for i, t in enumerate(topics)]
        [f.result() for f in futures]
```

### What to Look For
- All 4 agents complete successfully
- Final report incorporates all earlier insights
- No repeating content between agents
- Reports are detailed (2000+ tokens total)

## Common Issues & Fixes

**- Cannot connect to API**
- FastAPI not running on port 8000
- Run: `uvicorn agents_backend:app --reload --port 8000`

**- API key not found**
- Set OPENAI_API_KEY environment variable
- Or create .env file
- Verify with: `echo $OPENAI_API_KEY`

**- Research takes >3 minutes**
- GPT-4 API may be slow
- Switch to a differnt model in the code
- Or increase timeout (default 120s is fine)

**- Incomplete agent outputs**
- Increase max_tokens (currently 2500 per agent)
- Model hitting token limit, returning partial response
