"""
Mock LLM 3 Service
Simple FastAPI service simulating an LLM backend on port 8003
"""

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
import asyncio
from typing import Optional

app = FastAPI(title="Mock LLM3 Service", version="1.0.0")

class LLMRequest(BaseModel):
    model: str
    message: list

class LLMResponse(BaseModel):
    result: str
    model: str

@app.post("/llm3", response_model=LLMResponse)
async def llm3_endpoint(request: LLMRequest, authorization: Optional[str] = Header(None)):
    """Mock LLM3 endpoint - responds slowly (will timeout)"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    # Extract prompt from message
    prompt = request.message[0].get("content", "") if request.message else ""
    
    # Simulate LLM processing (slow - 15 seconds - will exceed 10s timeout)
    await asyncio.sleep(15)
    
    return LLMResponse(
        result=f"LLM3 Response: {prompt[:50]}... (processed slowly)",
        model="LLM3"
    )

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "Mock LLM3"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
