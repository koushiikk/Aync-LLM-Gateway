import logging
from fastapi import FastAPI, BackgroundTasks, Depends
from sqlalchemy.orm import Session
import json
from datetime import datetime

from schemas.schemas import chatRequest, chatResponse, LLMResult
from services import call_all_llms_parallel
from database.database import engine, Base
from models.models import chatlogs
from database.dependencies import get_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Async Multi-LLM Gateway",
    description="Call multiple LLMs in parallel with timeout handling",
    version="1.0.0"
)

def log_results_to_db(
    prompt: str,
    results: list[LLMResult],
    db: Session
):
    """
    Background task to log results to database without blocking the response
    """
    try:
        for result in results:
            # Only log successful results
            if result.status == 'success':
                log_entry = chatlogs(
                    prompt=prompt,
                    response=json.dumps(result.response),
                    model_name=result.model,
                    time_stamp=datetime.utcnow()
                )
                db.add(log_entry)
            else:
                # Log timeout/error results too
                log_entry = chatlogs(
                    prompt=prompt,
                    response=json.dumps({
                        'status': result.status,
                        'error': result.error
                    }),
                    model_name=result.model,
                    time_stamp=datetime.utcnow()
                )
                db.add(log_entry)
        
        db.commit()
        logger.info(f"Successfully logged results for prompt: {prompt[:50]}...")
    except Exception as e:
        logger.error(f"Error logging results to database: {str(e)}")
        db.rollback()
    finally:
        db.close()

@app.post("/query", response_model=chatResponse)
async def query_all_llms(
    request: chatRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Query all three LLMs in parallel with timeout handling.
    
    - **prompt**: The prompt to send to all LLMs
    
    Returns responses from all LLMs. Slow LLMs are timed out.
    Results are logged to database in the background without blocking.
    """
    
    # Call all LLMs in parallel (non-blocking)
    logger.info(f"Received prompt: {request.prompt[:50]}...")
    results = await call_all_llms_parallel(request.prompt, timeout=10)
    
    # Convert results to response format
    response_results = [
        LLMResult(
            model=r['model'],
            response=r['response'],
            status=r['status'],
            error=r.get('error')
        )
        for r in results
    ]
    
    # Add background task to log results (non-blocking)
    background_tasks.add_task(
        log_results_to_db,
        request.prompt,
        response_results,
        db
    )
    
    logger.info(f"Returning {len(response_results)} results")
    
    return chatResponse(results=response_results)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Async Multi-LLM Gateway"}

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Async Multi-LLM Gateway",
        "endpoints": {
            "POST /query": "Query all three LLMs in parallel",
            "GET /health": "Health check",
            "GET /docs": "API documentation"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
