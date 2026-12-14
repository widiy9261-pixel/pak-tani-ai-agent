import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from app.pipeline import create_job, read_job

app = FastAPI(title="Pak Tani Digital Agent API", version="0.1.0")

class JobRequest(BaseModel):
    topic: str = Field(min_length=4, max_length=300)
    duration_minutes: int = Field(default=10, ge=1, le=60)

def authorize(token):
    expected = os.getenv("AGENT_API_TOKEN", "")
    if expected and token != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Unauthorized")

@app.get("/health")
def health():
    return {"ok": True, "service": "pak-tani-ai-agent"}

@app.post("/jobs")
def submit_job(body: JobRequest, authorization: str | None = Header(default=None)):
    authorize(authorization)
    try:
        return create_job(body.topic, body.duration_minutes)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/jobs/{job_id}")
def get_job(job_id: str, authorization: str | None = Header(default=None)):
    authorize(authorization)
    job = read_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
