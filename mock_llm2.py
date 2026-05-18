"""
Mock LLM 2 Service
Simple FastAPI service simulating an LLM backend on port 8002
"""

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
import asyncio
from typing import Optional

app = FastAPI(title="Mock LLM2 Service", version="1.0.0")

class LLMRequest(BaseModel):
    model: str
    message: list

class LLMResponse(BaseModel):
    result: str
    model: str

@app.post("/llm2", response_model=LLMResponse)
async def llm2_endpoint(request: LLMRequest, authorization: Optional[str] = Header(None)):
    """Mock LLM2 endpoint - responds at medium speed"""
    
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    # Extract prompt from message
    prompt = request.message[0].get("content", "") if request.message else ""
    
    # Simulate LLM processing (medium - 5 seconds)
    await asyncio.sleep(5)
    
    return LLMResponse(
        result=f"LLM2 Response: {prompt[:50]}... (processed at medium speed)",
        model="LLM2"
    )

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "Mock LLM2"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
