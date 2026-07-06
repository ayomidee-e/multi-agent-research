from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import json
import os
from openai import OpenAI
import uuid
from datetime import datetime
from enum import Enum
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

research_jobs = {}

class ResearchRequest(BaseModel):
    topic: str

class ResearchStatus(str, Enum):
    PENDING = "pending"
    PLANNING = "planning"
    SEARCHING = "searching"
    CRITIQUING = "critiquing"
    WRITING = "writing"
    COMPLETE = "complete"
    FAILED = "failed"

def call_agent(role: str, task: str, context: Optional[str] = None) -> str:
    system_prompts = {
        "planner": "You are a research planner. Break down the topic into 3-4 specific, actionable research angles. Return your response in this format:\n\nANGLES:\n1. [angle]\n2. [angle]\n3. [angle]\n\nREASONING:\n[why these angles matter]",
        
        "searcher": "You are a research gatherer. Take the research angles and synthesize what you know about each. Organize by angle. Be specific and cite general knowledge where applicable.",
        
        "critic": "You are a fact-checker. Review the information for:\n- Obvious gaps or missing angles\n- Conflicting information\n- Claims that need verification\n\nProvide specific feedback on what's strong and what needs work.",
        
        "writer": "You are a professional report writer. Create a well-structured report with:\n- Executive Summary (2-3 sentences)\n- Key Findings (by topic area)\n- Analysis\n- Conclusions\n\nMake it polished and readable."
    }
    
    user_content = task
    if context:
        user_content = f"{context}\n\n{task}"
    
    messages = [
        {"role": "system", "content": system_prompts.get(role, "You are a helpful assistant.")},
        {"role": "user", "content": user_content}
    ]
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=messages,
        temperature=0.7,
        max_tokens=2500
    )
    
    return response.choices[0].message.content

def run_research_pipeline(job_id: str, topic: str):
    try:
        job = research_jobs[job_id]
        
        job["status"] = ResearchStatus.PLANNING
        plan_output = call_agent(
            "planner",
            f"Break down this topic into 3-4 research angles:\n\n{topic}"
        )
        job["steps"]["planner"] = plan_output
        
        job["status"] = ResearchStatus.SEARCHING
        search_output = call_agent(
            "searcher",
            f"Gather information on each angle.",
            context=f"Topic: {topic}\n\nResearch plan:\n{plan_output}"
        )
        job["steps"]["searcher"] = search_output
        
        job["status"] = ResearchStatus.CRITIQUING
        critic_output = call_agent(
            "critic",
            f"Review this information for accuracy, gaps, and issues.",
            context=f"Topic: {topic}\n\nGathered information:\n{search_output}"
        )
        job["steps"]["critic"] = critic_output
        
        job["status"] = ResearchStatus.WRITING
        report = call_agent(
            "writer",
            f"Write a comprehensive report.",
            context=f"Topic: {topic}\n\nGathered info:\n{search_output}\n\nCritical review:\n{critic_output}"
        )
        job["steps"]["writer"] = report
        job["final_report"] = report
        
        job["status"] = ResearchStatus.COMPLETE
        job["completed_at"] = datetime.now().isoformat()
    
    except Exception as e:
        job["status"] = ResearchStatus.FAILED
        job["error"] = str(e)

@app.post("/research")
async def research(request: ResearchRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]
    
    research_jobs[job_id] = {
        "id": job_id,
        "topic": request.topic,
        "status": ResearchStatus.PENDING,
        "steps": {},
        "final_report": None,
        "created_at": datetime.now().isoformat(),
        "completed_at": None,
        "error": None
    }
    
    background_tasks.add_task(run_research_pipeline, job_id, request.topic)
    
    return {
        "job_id": job_id,
        "status": "started"
    }

@app.get("/research/{job_id}")
async def get_research(job_id: str):
    if job_id not in research_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = research_jobs[job_id]
    
    return {
        "id": job["id"],
        "topic": job["topic"],
        "status": job["status"],
        "planner": job["steps"].get("planner", ""),
        "searcher": job["steps"].get("searcher", ""),
        "critic": job["steps"].get("critic", ""),
        "writer": job["steps"].get("writer", ""),
        "final_report": job["final_report"],
        "created_at": job["created_at"],
        "completed_at": job["completed_at"],
        "error": job["error"]
    }

@app.get("/health")
async def health():
    return {"status": "ok"}