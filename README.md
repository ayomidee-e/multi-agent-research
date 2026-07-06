# Multi-Agent Research Assistant

Research and report generation using four AI agents working in sequence. Planner → Searcher → Critic → Writer.

## How It Works

Each agent receives the previous agent's output as context:
- **Planner**: Breaks topic into research angles
- **Searcher**: Gathers information on each angle
- **Critic**: Fact-checks and flags gaps
- **Writer**: Synthesizes into a polished report

## Stack

- FastAPI (backend orchestration)
- Streamlit (frontend)
- OpenAI GPT-4 (agents)
- Python

## Quick Start

- See [QUICKSTART.md](QUICKSTART.md) for setup and running instructions.
- See [ARCHITECTURE.md](ARCHITECTURE.md) for full system design, scaling patterns, and how it works.

## Files

- `agents_backend.py` — Production-pattern backend with job tracking
- `app_streamlit.py` — UI with real-time polling
- `app_streamlit.py` — Simple UI

## License

MIT
