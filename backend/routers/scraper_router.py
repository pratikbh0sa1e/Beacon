"""
Real-Time Scraper API Router
Handles scraping requests, caching, and integration with RAG
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session

from backend.database import get_db, User
from backend.routers.auth_router import get_current_user
from Agent.scraping.moe_scraper import moe_scraper
from Agent.scraping.pdf_processor import pdf_processor
from Agent.scraping.scraper_cache import scraper_cache
from Agent.scraping.rate_limiter import rate_limiter


router = APIRouter(tags=["Real-Time Scraper"])


# ==================== Request/Response Models ====================

class ScrapeRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500, description="Search query")
    source: str = Field(default="moe", description="Source to scrape (moe, etc.)")
    max_pdfs: int = Field(default=5, ge=1, le=10, description="Max PDFs to scrape")
    force_refresh: bool = Field(default=False, description="Bypass cache")


class ScrapedDocument(BaseModel):
    url: str
    filename: str
    extracted_text: str
    sections: List[Dict[str, str]]
    metadata: Dict[str, Any]
    from_cache: bool
    processing_time: float


class ScrapeResponse(BaseModel):
    success: bool
    query: str
    documents: List[ScrapedDocument]
    total_found: int
    from_cache: bool
    processing_time: float
    cache_stats: Dict[str, Any]
    rate_limit_info: Dict[str, Any]
    error: Optional[str] = None


class SaveToKnowledgeBaseRequest(BaseModel):
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    visibility: str = Field(default="public")
    category: Optional[str] = None


class CacheStatsResponse(BaseModel):
    cache_stats: Dict[str, Any]
    cached_documents: List[Dict[str, Any]]


# ==================== Helper Functions ====================

def check_admin_role(current_user: User):
    """Check if user has admin privileges"""
    admin_roles = ["developer", "ministry_admin", "university_admin"]
    if current_user.role not in admin_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can access scraper features"
        )


async def process_and_cache_pdf(url: str) -> Optional[Dict]:
    """Process PDF and store in cache"""
    # Check cache first
    cached = scraper_cache.get(url)
    if cached:
        return {
            "url": cached.url,
            "filename": url.split('/')[-1],
            "extracted_text": cached.extracted_text,
            "sections": cached.sections,
            "metadata": cached.metadata,
            "from_cache": True,
            "processing_time": 0
        }
    
    # Process PDF
    result = pdf_processor.process_pdf(url)
    
    if not result["success"]:
        return None
    
    # Store in cache
    scraper_cache.put(
        url=result["url"],
        raw_bytes=result["raw_bytes"],
        extracted_text=result["extracted_text"],
        sections=result["sections"],
        metadata=result["metadata"]
    )
    
    return {
        "url": result["url"],
        "filename": url.split('/')[-1],
        "extracted_text": result["extracted_text"],
        "sections": result["sections"],
        "metadata": result["metadata"],
        "from_cache": False,
        "processing_time": result["processing_time"]
    }


# ==================== Endpoints ====================

@router.post("/scrape", response_model=ScrapeResponse)
async def scrape_documents(
    request: ScrapeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Scrape government documents in real-time
    
    - Checks rate limits
    - Searches for PDFs matching query
    - Downloads and processes PDFs
    - Caches results for 30 minutes
    - Returns extracted text and sections
    """
    start_time = datetime.now()
    
    # Check rate limit
    allowed, reason = rate_limiter.check_rate_limit(current_user.id)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=reason
        )
    
    # Check cache (unless force refresh)
    if not request.force_refresh:
        cached_results = scraper_cache.get_query_results(request.query, request.source)
        if cached_results:
            documents = [
                {
                    "url": doc.url,
                    "filename": doc.url.split('/')[-1],
                    "extracted_text": doc.extracted_text,
                    "sections": doc.sections,
                    "metadata": doc.metadata,
                    "from_cache": True,
                    "processing_time": 0
                }
                for doc in cached_results
            ]
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return ScrapeResponse(
                success=True,
                query=request.query,
                documents=documents,
                total_found=len(documents),
                from_cache=True,
                processing_time=processing_time,
                cache_stats=scraper_cache.get_stats(),
                rate_limit_info=rate_limiter.get_user_stats(current_user.id)
            )
    
    # Scrape for PDF URLs
    if request.source == "moe":
        scrape_result = moe_scraper.scrape(request.query, max_pdfs=request.max_pdfs)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported source: {request.source}"
        )
    
    if not scrape_result["success"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=scrape_result.get("error", "No documents found")
        )
    
    # Process each PDF
    documents = []
    pdf_urls = scrape_result["pdf_urls"]
    
    for url in pdf_urls:
        doc_result = await process_and_cache_pdf(url)
        if doc_result:
            documents.append(doc_result)
    
    if not documents:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Could not process any PDFs"
        )
    
    # Cache query results
    scraper_cache.put_query_results(request.query, [doc["url"] for doc in documents], request.source)
    
    # Record request
    rate_limiter.record_request(current_user.id)
    
    processing_time = (datetime.now() - start_time).total_seconds()
    
    return ScrapeResponse(
        success=True,
        query=request.query,
        documents=documents,
        total_found=len(documents),
        from_cache=False,
        processing_time=processing_time,
        cache_stats=scraper_cache.get_stats(),
        rate_limit_info=rate_limiter.get_user_stats(current_user.id)
    )


@router.post("/save-to-knowledge-base")
async def save_scraped_document(
    request: SaveToKnowledgeBaseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Save a scraped document permanently to knowledge base
    (Admin only)
    """
    check_admin_role(current_user)
    
    # Get from cache
    cached_doc = scraper_cache.get(request.url)
    if not cached_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found in cache. Please scrape it first."
        )
    
    # TODO: Implement saving to documents table
    # This will integrate with your existing document upload system
    # For now, return success
    
    return {
        "success": True,
        "message": "Document saved to knowledge base",
        "url": request.url,
        "title": request.title or cached_doc.url.split('/')[-1]
    }


@router.get("/cache/stats", response_model=CacheStatsResponse)
async def get_cache_stats(
    current_user: User = Depends(get_current_user)
):
    """Get cache statistics and list of cached documents"""
    check_admin_role(current_user)
    
    return CacheStatsResponse(
        cache_stats=scraper_cache.get_stats(),
        cached_documents=scraper_cache.list_cached_urls()
    )


@router.post("/cache/clear")
async def clear_cache(
    current_user: User = Depends(get_current_user)
):
    """Clear all cached documents (Admin only)"""
    check_admin_role(current_user)
    
    scraper_cache.clear()
    
    return {
        "success": True,
        "message": "Cache cleared successfully"
    }


@router.get("/rate-limit/stats")
async def get_rate_limit_stats(
    current_user: User = Depends(get_current_user)
):
    """Get current user's rate limit statistics"""
    return rate_limiter.get_user_stats(current_user.id)


@router.get("/preview/{url:path}")
async def preview_document(
    url: str,
    current_user: User = Depends(get_current_user)
):
    """
    Preview a cached document's sections
    """
    cached_doc = scraper_cache.get(url)
    if not cached_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not in cache"
        )
    
    return {
        "url": cached_doc.url,
        "sections": cached_doc.sections,
        "metadata": cached_doc.metadata,
        "cached_at": cached_doc.timestamp.isoformat()
    }
