# Quick Start

## Before You Run
Export your OpenAI API key:
```bash
export OPENAI_API_KEY="sk-..."
```

Or create `.env`:
```
OPENAI_API_KEY=sk-...
```

## Run It (Two Terminals)

**Terminal 1: Backend**
```bash
pip install -r requirements.txt
uvicorn agents_backend:app --reload --port 8000
```

**Terminal 2: Frontend**
```bash
streamlit run app_streamlit.py
```

Opens at http://localhost:8501
