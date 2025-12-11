from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uuid
import asyncio
from datetime import datetime

from main import DeepResearchOrchestrator, ResearchResult

app = FastAPI(title="Deep Research Agent API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for results (replace with DB in production)
research_results: Dict[str, Dict[str, Any]] = {}

class ResearchRequest(BaseModel):
    query: str
    max_iterations: int = 3
    search_provider: str = "tavily"

class ResearchResponse(BaseModel):
    session_id: str
    status: str
    message: str

def run_research_task(session_id: str, query: str, max_iterations: int, search_provider: str):
    """Run research in background and store result."""
    try:
        research_results[session_id] = {
            "status": "running",
            "query": query,
            "created_at": datetime.now().isoformat(),
            "logs": []
        }
        
        # Custom orchestrator that captures logs
        orchestrator = DeepResearchOrchestrator(
            search_provider=search_provider,
            max_iterations=max_iterations,
            verbose=True
        )
        
        # Monkey patch log to capture progress
        original_log = orchestrator.log
        def distinct_log(message: str):
            print(f"[Task {session_id}] {message}")
            if session_id in research_results:
                research_results[session_id]["logs"].append({
                    "timestamp": datetime.now().isoformat(),
                    "message": message
                })
        orchestrator.log = distinct_log
        
        result = orchestrator.research(query)
        
        research_results[session_id]["status"] = "completed"
        research_results[session_id]["result"] = {
            "report": result.report,
            "sources": result.sources,
            "metadata": result.metadata
        }
        
    except Exception as e:
        print(f"Error in task {session_id}: {e}")
        research_results[session_id]["status"] = "failed"
        research_results[session_id]["error"] = str(e)

@app.post("/api/research", response_model=ResearchResponse)
async def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    """Start a new research task."""
    session_id = str(uuid.uuid4())
    
    background_tasks.add_task(
        run_research_task,
        session_id,
        request.query,
        request.max_iterations,
        request.search_provider
    )
    
    return ResearchResponse(
        session_id=session_id,
        status="started",
        message="Research task started in background"
    )

@app.get("/api/research/{session_id}")
async def get_research_status(session_id: str):
    """Get status and results of a research task."""
    if session_id not in research_results:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return research_results[session_id]

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
