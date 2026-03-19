"""
Pydantic schemas — Request and Response models for the API
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class PriorityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# ─────────────────────────────────────────
#  REQUEST SCHEMAS
# ─────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    fir_text: str = Field(
        ...,
        min_length=20,
        max_length=5000,
        description="Raw FIR / case description text",
        example="Thieves broke the balcony door of my house at night and stole cash worth Rs. 50,000."
    )
    complainant_name: Optional[str] = Field(None, description="Optional complainant name")
    case_date: Optional[str] = Field(None, description="Optional date string (YYYY-MM-DD)")
    severity_hint: Optional[int] = Field(None, ge=1, le=10, description="Optional severity hint (1-10)")


class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=5000)


# ─────────────────────────────────────────
#  RESPONSE SCHEMAS
# ─────────────────────────────────────────

class SimilarCase(BaseModel):
    case_id: str
    summary: str
    crime_type: str
    ipc_sections: List[str]
    priority: PriorityLevel
    similarity_score: float
    verdict_hint: Optional[str] = None


class PhaseResult(BaseModel):
    phase: int
    name: str
    status: str          # "success" | "error"
    duration_ms: float
    output: dict


class AnalyzeResponse(BaseModel):
    # Input echo
    original_text: str

    # Phase 1 — Summarizer
    summary: str

    # Phase 2 — Classifier
    crime_type: str
    classification_confidence: float
    classification_scores: dict   # {crime: confidence}

    # Phase 3 — Retriever
    similar_cases: List[SimilarCase]

    # Phase 4 — Priority
    priority: PriorityLevel
    priority_reason: str

    # Phase 5 — IPC
    ipc_sections: List[str]
    ipc_probabilities: dict       # {ipc_section: probability}

    # Meta
    case_id: str
    processed_at: datetime
    total_duration_ms: float
    phase_breakdown: List[PhaseResult]


class SummarizeResponse(BaseModel):
    original_text: str
    summary: str
    duration_ms: float


class HealthResponse(BaseModel):
    status: str
    models_loaded: dict
    version: str = "1.0.0"
