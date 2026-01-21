from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import os
from .llm_client import LLMClient

app = FastAPI(title="AI Resume Builder - Starter API")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    # Allow running without key for local non-LLM testing, but endpoints will fail
    pass

llm = LLMClient(api_key=OPENAI_API_KEY)

class SummaryRequest(BaseModel):
    resume_text: str
    target_role: Optional[str] = None
    length: Optional[str] = "short"  # short | medium | long

class TailorRequest(BaseModel):
    resume_text: str
    job_description: str
    bullets: Optional[int] = 6
    tone: Optional[str] = "professional"  # friendly | professional | concise

class SummaryResponse(BaseModel):
    summary: str

class TailorResponse(BaseModel):
    tailored_bullets: List[str]
    keywords: List[str]

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/generate-summary", response_model=SummaryResponse)
async def generate_summary(req: SummaryRequest):
    if not req.resume_text.strip():
        raise HTTPException(status_code=400, detail="resume_text is required")
    summary = await llm.generate_summary(req.resume_text, role=req.target_role, length=req.length)
    return {"summary": summary}

@app.post("/tailor-bullets", response_model=TailorResponse)
async def tailor_bullets(req: TailorRequest):
    if not req.resume_text.strip() or not req.job_description.strip():
        raise HTTPException(status_code=400, detail="resume_text and job_description are required")
    result = await llm.tailor_bullets(req.resume_text, req.job_description, bullets=req.bullets, tone=req.tone)
    return result