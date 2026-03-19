"""
ML Legal Decision Support System — FastAPI Entry Point
NIT Goa
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger

from app.core.config import settings
from app.api.routes import router
from app.models.loader import ModelRegistry


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML models on startup, clean up on shutdown."""
    logger.info("🚀 Starting ML Legal Decision Support System...")
    registry = ModelRegistry()
    await registry.load_all()
    app.state.models = registry
    logger.info("✅ All models loaded. API ready.")
    yield
    logger.info("🛑 Shutting down. Releasing model resources...")


app = FastAPI(
    title="ML Legal Decision Support System",
    description="5-Phase ML pipeline for Indian court case analysis",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"status": "running", "system": "ML Legal Decision Support System v1.0"}
