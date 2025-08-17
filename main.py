from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import logging
import os
from cv_processor import CVProcessor
from job_matcher import JobMatcher

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="CV Match Chatbot API",
    description="An AI-powered recruiter assistant that matches job descriptions with candidate CVs",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Initialize CV processor and job matcher
cv_processor = None
job_matcher = None

class JobMatchRequest(BaseModel):
    job_description: str
    n_results: Optional[int] = 5

class JobMatchResponse(BaseModel):
    answer: str
    candidates: list

@app.on_event("startup")
async def startup_event():
    """Initialize the CV processor and job matcher on startup."""
    global cv_processor, job_matcher
    
    try:
        logger.info("Initializing CV processor...")
        cv_processor = CVProcessor()
        
        # Check if CVs are already processed
        try:
            count = cv_processor.collection.count()
            if count == 0:
                logger.info("No CVs found in database, processing CVs...")
                cv_processor.process_cvs()
            else:
                logger.info(f"Found {count} CV chunks in database")
        except Exception as e:
            logger.warning(f"Error checking CV count: {e}")
            cv_processor.process_cvs()
        
        logger.info("Initializing job matcher...")
        job_matcher = JobMatcher(cv_processor)
        
        logger.info("Startup completed successfully!")
        
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "CV Match Chatbot API",
        "version": "1.0.0",
        "endpoints": {
            "/match": "POST - Match CVs against a job description",
            "/health": "GET - Health check",
            "/docs": "GET - API documentation"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    global cv_processor, job_matcher
    
    if cv_processor is None or job_matcher is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    try:
        # Check if ChromaDB is accessible
        count = cv_processor.collection.count()
        return {
            "status": "healthy",
            "cv_count": count,
            "message": "CV Match Chatbot API is running"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")

@app.post("/match", response_model=JobMatchResponse)
async def match_cvs(request: JobMatchRequest):
    """Match CVs against a job description."""
    global job_matcher
    
    if job_matcher is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    try:
        logger.info(f"Processing job match request: {request.job_description[:100]}...")
        
        # Get ranked candidates
        ranked_candidates = job_matcher.rank_candidates_for_job(
            request.job_description, 
            request.n_results
        )
        
        if not ranked_candidates:
            return JobMatchResponse(
                answer="No suitable candidates found for this job description.",
                candidates=[]
            )
        
        # Generate formatted response
        response_text = job_matcher.generate_ranking_response(
            request.job_description, 
            request.n_results
        )
        
        # Format candidates for API response
        candidates_list = []
        for candidate in ranked_candidates:
            candidates_list.append({
                "name": candidate["candidate_name"],
                "score": round(candidate["final_score"] * 10, 1),
                "match_score": round(candidate["match_score"], 2),
                "experience_years": candidate["experience_years"],
                "preview": candidate["combined_text"][:200] + "..." if len(candidate["combined_text"]) > 200 else candidate["combined_text"]
            })
        
        return JobMatchResponse(
            answer=response_text,
            candidates=candidates_list
        )
        
    except Exception as e:
        logger.error(f"Error processing match request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/candidates")
async def get_all_candidates():
    """Get list of all candidates in the database."""
    global cv_processor
    
    if cv_processor is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    try:
        # Get all data from ChromaDB
        all_data = cv_processor.collection.get()
        
        # Extract unique candidate names
        candidates = set()
        for metadata in all_data["metadatas"]:
            candidates.add(metadata["candidate_name"])
        
        return {
            "candidates": sorted(list(candidates)),
            "total_count": len(candidates),
            "total_chunks": len(all_data["ids"])
        }
        
    except Exception as e:
        logger.error(f"Error getting candidates: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


