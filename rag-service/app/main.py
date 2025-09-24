import os
import sys
import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from .rag import get_chain, query_with_sources

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="InsightSphere RAG Service",
    description="AI-powered code analysis and Q&A service using Gemini",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class QueryRequest(BaseModel):
    question: str = Field(..., description="Question to ask about the codebase")
    collection: str = Field(default="insightsphere_codebase", description="Vector store collection name")
    top_k: int = Field(default=6, ge=1, le=20, description="Number of documents to retrieve")
    temperature: float = Field(default=0.1, ge=0.0, le=1.0, description="LLM temperature for response generation")
    user_id: Optional[str] = Field(None, description="User ID for tracking")

class SourceDocument(BaseModel):
    content: str
    metadata: Dict[str, Any]

class QueryResponse(BaseModel):
    success: bool = True
    answer: str
    sources: List[SourceDocument] = []
    collection: str
    top_k: int
    timestamp: str
    user_id: Optional[str] = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None
    timestamp: str

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc) if os.getenv("NODE_ENV") == "development" else None,
            timestamp=__import__("datetime").datetime.utcnow().isoformat()
        ).dict()
    )

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "rag-service", "timestamp": __import__("datetime").datetime.utcnow().isoformat()}

# Main query endpoint with enhanced error handling
@app.post("/query", response_model=QueryResponse)
async def query_codebase(req: QueryRequest):
    """
    Query the codebase using RAG with Gemini AI
    
    Returns answer with source document references for transparency
    """
    try:
        logger.info(f"Processing query: {req.question[:100]}... for collection: {req.collection}")
        
        # Validate collection exists (basic check)
        if not req.collection or len(req.collection.strip()) == 0:
            raise HTTPException(status_code=400, detail="Collection name cannot be empty")
        
        # Query with sources
        result = query_with_sources(
            collection=req.collection,
            question=req.question,
            top_k=req.top_k,
            temperature=req.temperature
        )
        
        # Format response
        sources = [SourceDocument(**source) for source in result["sources"]]
        
        response = QueryResponse(
            answer=result["answer"],
            sources=sources,
            collection=result["collection"],
            top_k=result["top_k"],
            timestamp=__import__("datetime").datetime.utcnow().isoformat(),
            user_id=req.user_id
        )
        
        logger.info(f"Query completed successfully for user: {req.user_id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

# Legacy endpoint for backward compatibility
@app.post("/query/simple")
async def simple_query(req: QueryRequest):
    """Legacy simple query endpoint without sources"""
    try:
        chain = get_chain(collection=req.collection, top_k=req.top_k, temperature=req.temperature)
        result = chain.invoke({"query": req.question})
        answer = result.get("result") or result.get("answer") or ""
        return {"answer": answer}
    except Exception as e:
        logger.error(f"Simple query failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Collections endpoint
@app.get("/collections")
async def list_collections():
    """List available vector store collections"""
    try:
        # This would need to be implemented based on your vector store
        # For now, return default collection
        return {
            "collections": ["insightsphere_codebase"],
            "default": "insightsphere_codebase"
        }
    except Exception as e:
        logger.error(f"Failed to list collections: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve collections")
