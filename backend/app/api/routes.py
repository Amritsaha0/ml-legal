"""
API Routes — all endpoints for the ML Legal Decision Support System
"""

import time
from fastapi import APIRouter, Request, HTTPException
from loguru import logger

from app.schemas.models import (
    AnalyzeRequest, AnalyzeResponse,
    SummarizeRequest, SummarizeResponse,
    HealthResponse,
)
from app.services.pipeline import PipelineService

router = APIRouter()


def get_pipeline(request: Request) -> PipelineService:
    models = request.app.state.models
    return PipelineService(models)


# ─────────────────────────────────────────────────────────
#  HEALTH CHECK
# ─────────────────────────────────────────────────────────
@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check(request: Request):
    models = request.app.state.models
    return HealthResponse(
        status="healthy",
        models_loaded=models.status(),
    )


# ─────────────────────────────────────────────────────────
#  FULL PIPELINE ANALYZE
# ─────────────────────────────────────────────────────────
@router.post("/analyze", response_model=AnalyzeResponse, tags=["Pipeline"])
async def analyze_fir(body: AnalyzeRequest, request: Request):
    """
    Run the full 5-phase ML pipeline on raw FIR text.

    Returns: summary, crime type, similar cases, priority, and IPC sections.
    """
    logger.info(f"[/analyze] Received FIR ({len(body.fir_text)} chars)")
    try:
        pipeline = get_pipeline(request)
        result = await pipeline.analyze(
            fir_text=body.fir_text,
            severity_hint=body.severity_hint or 5,
        )
        return result
    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")


# ─────────────────────────────────────────────────────────
#  SUMMARIZE ONLY (Phase 1)
# ─────────────────────────────────────────────────────────
@router.post("/summarize", response_model=SummarizeResponse, tags=["Pipeline"])
async def summarize(body: SummarizeRequest, request: Request):
    """Summarize raw case text (Phase 1 only)."""
    t0 = time.time()
    try:
        models = request.app.state.models
        result = models.summarizer(
            body.text[:1024],
            max_length=130,
            min_length=30,
            do_sample=False,
            truncation=True,
        )
        summary = result[0]["summary_text"]
        return SummarizeResponse(
            original_text=body.text,
            summary=summary,
            duration_ms=round((time.time() - t0) * 1000, 2),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────────────────────
#  LIST CASES (from FAISS store)
# ─────────────────────────────────────────────────────────
@router.get("/cases", tags=["Cases"])
async def list_cases(request: Request, limit: int = 20, offset: int = 0):
    """List stored cases from the vector store."""
    store = request.app.state.models.case_store
    return {
        "total": len(store),
        "cases": store[offset: offset + limit],
    }
