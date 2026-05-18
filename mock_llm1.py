"""
Mock LLM 1 Service
Simple FastAPI service simulating an LLM backend on port 8001
"""

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
import asyncio
from typing import Optional

app = FastAPI(title="Mock LLM1 Service", version="1.0.0")

class LLMRequest(BaseModel):
    model: str
    message: list

class LLMResponse(BaseModel):
    result: str
    model: str

@app.post("/llm1", response_model=LLMResponse)
async def llm1_endpoint(request: LLMRequest, authorization: Optional[str] = Header(None)):
    """Mock LLM1 endpoint - responds quickly"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    # Extract prompt from message
    prompt = request.message[0].get("content", "") if request.message else ""
    
    # Simulate LLM processing (fast - 2 seconds)
    await asyncio.sleep(2)
    
    return LLMResponse(
        result=f"LLM1 Response: {prompt[:50]}... (processed quickly)",
        model="LLM1"
    )

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "Mock LLM1"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
