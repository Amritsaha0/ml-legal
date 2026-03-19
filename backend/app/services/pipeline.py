"""
Pipeline Service — Orchestrates the 5-phase ML pipeline.

Phase 1: Summarize raw FIR text       (BART)
Phase 2: Classify crime type           (fine-tuned BERT)
Phase 3: Retrieve similar cases        (SentenceTransformer + FAISS)
Phase 4: Assign case priority          (Decision Tree)
Phase 5: Predict IPC sections          (BERT multi-label)
"""

import time
import uuid
from datetime import datetime
from typing import List, Tuple
import torch
import torch.nn.functional as F
import numpy as np
from loguru import logger

from app.core.config import settings
from app.schemas.models import (
    AnalyzeResponse, SimilarCase, PhaseResult, PriorityLevel
)


class PipelineService:
    """Executes the full 5-phase pipeline on a single FIR text input."""

    def __init__(self, models):
        self.models = models

    async def analyze(self, fir_text: str, severity_hint: int = 5) -> AnalyzeResponse:
        overall_start = time.time()
        phases: List[PhaseResult] = []
        case_id = str(uuid.uuid4())[:8].upper()

        # ─── PHASE 1: SUMMARIZE ───────────────────────────────────────────────
        summary, p1 = await self._phase1_summarize(fir_text)
        phases.append(p1)

        # ─── PHASE 2: CLASSIFY ────────────────────────────────────────────────
        crime_type, confidence, all_scores, p2 = await self._phase2_classify(summary)
        phases.append(p2)

        # ─── PHASE 3: RETRIEVE SIMILAR ────────────────────────────────────────
        similar_cases, p3 = await self._phase3_retrieve(summary)
        phases.append(p3)

        # ─── PHASE 4: PRIORITY ────────────────────────────────────────────────
        priority, priority_reason, p4 = await self._phase4_priority(
            crime_type, severity_hint, fir_text
        )
        phases.append(p4)

        # ─── PHASE 5: IPC PREDICTION ──────────────────────────────────────────
        ipc_sections, ipc_probs, p5 = await self._phase5_ipc(summary, crime_type)
        phases.append(p5)

        total_ms = (time.time() - overall_start) * 1000

        return AnalyzeResponse(
            original_text=fir_text,
            summary=summary,
            crime_type=crime_type,
            classification_confidence=round(confidence, 4),
            classification_scores={k: round(v, 4) for k, v in all_scores.items()},
            similar_cases=similar_cases,
            priority=priority,
            priority_reason=priority_reason,
            ipc_sections=ipc_sections,
            ipc_probabilities={k: round(v, 4) for k, v in ipc_probs.items()},
            case_id=case_id,
            processed_at=datetime.utcnow(),
            total_duration_ms=round(total_ms, 2),
            phase_breakdown=phases,
        )

    # ─────────────────────────────────────────────────────────────────────────
    #  PHASE 1 — SUMMARIZER
    # ─────────────────────────────────────────────────────────────────────────
    async def _phase1_summarize(self, text: str) -> Tuple[str, PhaseResult]:
        t0 = time.time()
        try:
            # Truncate very long inputs to model's safe limit
            truncated = text[:1024]
            result = self.models.summarizer(
                truncated,
                max_length=130,
                min_length=30,
                do_sample=False,
                truncation=True,
            )
            summary = result[0]["summary_text"]
            status = "success"
        except Exception as e:
            logger.error(f"Phase 1 error: {e}")
            summary = text[:200] + "..."   # Fallback: truncate original
            status = "error"

        ms = (time.time() - t0) * 1000
        return summary, PhaseResult(
            phase=1, name="Summarizer",
            status=status, duration_ms=round(ms, 2),
            output={"summary": summary},
        )

    # ─────────────────────────────────────────────────────────────────────────
    #  PHASE 2 — CLASSIFICATION
    # ─────────────────────────────────────────────────────────────────────────
    async def _phase2_classify(
        self, text: str
    ) -> Tuple[str, float, dict, PhaseResult]:
        t0 = time.time()
        try:
            inputs = self.models.classifier_tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            ).to(self.models.device)

            with torch.no_grad():
                logits = self.models.classifier_model(**inputs).logits

            probs = F.softmax(logits, dim=-1)[0].cpu().numpy()
            pred_idx = int(np.argmax(probs))
            crime_type = settings.CRIME_CATEGORIES[pred_idx]
            confidence = float(probs[pred_idx])
            all_scores = {
                cat: float(probs[i])
                for i, cat in enumerate(settings.CRIME_CATEGORIES)
            }
            status = "success"
        except Exception as e:
            logger.error(f"Phase 2 error: {e}")
            # Rule-based fallback using keyword matching
            crime_type, confidence, all_scores = self._keyword_classify(text)
            status = "fallback"

        ms = (time.time() - t0) * 1000
        return crime_type, confidence, all_scores, PhaseResult(
            phase=2, name="Classifier",
            status=status, duration_ms=round(ms, 2),
            output={"crime_type": crime_type, "confidence": confidence},
        )

    def _keyword_classify(self, text: str) -> Tuple[str, float, dict]:
        """Rule-based fallback when model is not yet fine-tuned."""
        text_lower = text.lower()
        keyword_map = {
            "Theft":      ["stole", "theft", "snatched", "robbed", "missing"],
            "Assault":    ["beat", "hit", "attack", "assault", "injury", "hurt"],
            "Cybercrime": ["hack", "phishing", "online", "cyber", "fraud email", "otp"],
            "Fraud":      ["cheat", "deceive", "fraud", "fake", "forged", "scam"],
            "Burglary":   ["broke", "break-in", "entry", "trespass", "balcony", "door"],
        }
        scores = {}
        for crime, keywords in keyword_map.items():
            scores[crime] = sum(1 for kw in keywords if kw in text_lower) / len(keywords)

        best = max(scores, key=scores.get)
        total = sum(scores.values()) or 1
        norm = {k: v / total for k, v in scores.items()}
        return best, norm.get(best, 0.5), norm

    # ─────────────────────────────────────────────────────────────────────────
    #  PHASE 3 — CASE RETRIEVER
    # ─────────────────────────────────────────────────────────────────────────
    async def _phase3_retrieve(
        self, text: str, top_k: int = 3
    ) -> Tuple[List[SimilarCase], PhaseResult]:
        t0 = time.time()
        similar = []
        try:
            if self.models.faiss_index.ntotal == 0:
                raise ValueError("FAISS index is empty. Build index first.")

            embedding = self.models.retriever.encode(
                [text], normalize_embeddings=True
            )
            scores, indices = self.models.faiss_index.search(
                np.array(embedding, dtype=np.float32), top_k
            )

            for score, idx in zip(scores[0], indices[0]):
                if idx < 0 or idx >= len(self.models.case_store):
                    continue
                case = self.models.case_store[idx]
                similar.append(SimilarCase(
                    case_id=case["case_id"],
                    summary=case["summary"],
                    crime_type=case["crime_type"],
                    ipc_sections=case["ipc_sections"],
                    priority=PriorityLevel(case["priority"]),
                    similarity_score=round(float(score), 4),
                    verdict_hint=case.get("verdict_hint"),
                ))
            status = "success"
        except Exception as e:
            logger.warning(f"Phase 3: {e} — returning empty similar cases.")
            status = "no_index"

        ms = (time.time() - t0) * 1000
        return similar, PhaseResult(
            phase=3, name="Case Retriever",
            status=status, duration_ms=round(ms, 2),
            output={"retrieved_count": len(similar)},
        )

    # ─────────────────────────────────────────────────────────────────────────
    #  PHASE 4 — PRIORITY ASSIGNER
    # ─────────────────────────────────────────────────────────────────────────
    async def _phase4_priority(
        self, crime_type: str, severity_hint: int, text: str
    ) -> Tuple[PriorityLevel, str, PhaseResult]:
        t0 = time.time()
        try:
            if self.models.priority_model is not None:
                # Use trained Decision Tree
                crime_idx = settings.CRIME_CATEGORIES.index(crime_type)
                features = np.array([[crime_idx, severity_hint, len(text)]])
                label_idx = self.models.priority_model.predict(features)[0]
                priority_str = settings.PRIORITY_LEVELS[label_idx]
                reason = "Predicted by Decision Tree classifier."
            else:
                # Rule-based fallback
                priority_str, reason = self._rule_based_priority(crime_type, severity_hint, text)

            priority = PriorityLevel(priority_str)
            status = "success"
        except Exception as e:
            logger.error(f"Phase 4 error: {e}")
            priority = PriorityLevel.MEDIUM
            reason = "Fallback: unable to determine priority."
            status = "error"

        ms = (time.time() - t0) * 1000
        return priority, reason, PhaseResult(
            phase=4, name="Priority Assigner",
            status=status, duration_ms=round(ms, 2),
            output={"priority": priority, "reason": reason},
        )

    def _rule_based_priority(self, crime_type: str, severity: int, text: str) -> Tuple[str, str]:
        """Rule-based priority when model is untrained."""
        text_lower = text.lower()
        high_flags = ["murder", "rape", "kidnap", "weapon", "gun", "acid", "death", "killed"]
        if any(flag in text_lower for flag in high_flags):
            return "HIGH", "High-severity keywords detected (violence/human rights)."
        if crime_type in ["Assault"] or severity >= 7:
            return "HIGH", f"Crime type '{crime_type}' with severity {severity}/10 flagged HIGH."
        if crime_type in ["Burglary", "Cybercrime"] or severity >= 4:
            return "MEDIUM", f"Crime type '{crime_type}' assigned MEDIUM priority."
        return "LOW", "Low severity, no urgent flags detected."

    # ─────────────────────────────────────────────────────────────────────────
    #  PHASE 5 — IPC MULTI-LABEL PREDICTION
    # ─────────────────────────────────────────────────────────────────────────
    async def _phase5_ipc(
        self, text: str, crime_type: str, threshold: float = 0.35
    ) -> Tuple[List[str], dict, PhaseResult]:
        t0 = time.time()
        try:
            inputs = self.models.ipc_tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            ).to(self.models.device)

            with torch.no_grad():
                logits = self.models.ipc_model(**inputs).logits

            # Sigmoid for multi-label
            probs = torch.sigmoid(logits)[0].cpu().numpy()
            ipc_probs = {
                label: float(prob)
                for label, prob in zip(settings.IPC_SECTIONS, probs)
            }

            # Filter by threshold; always return top-2 minimum
            above = [(k, v) for k, v in ipc_probs.items() if v >= threshold]
            above.sort(key=lambda x: x[1], reverse=True)
            if len(above) < 2:
                above = sorted(ipc_probs.items(), key=lambda x: x[1], reverse=True)[:2]

            ipc_sections = [k for k, _ in above]
            status = "success"
        except Exception as e:
            logger.error(f"Phase 5 error: {e}")
            # Fallback: keyword-based IPC map
            ipc_sections, ipc_probs = self._fallback_ipc(crime_type)
            status = "fallback"

        ms = (time.time() - t0) * 1000
        return ipc_sections, ipc_probs, PhaseResult(
            phase=5, name="IPC Predictor",
            status=status, duration_ms=round(ms, 2),
            output={"ipc_sections": ipc_sections},
        )

    def _fallback_ipc(self, crime_type: str) -> Tuple[List[str], dict]:
        crime_ipc_map = {
            "Theft":      [("IPC_379", 0.91), ("IPC_380", 0.85)],
            "Assault":    [("IPC_323", 0.90), ("IPC_325", 0.78)],
            "Cybercrime": [("IPC_66",  0.92), ("IPC_66C", 0.80), ("IPC_420", 0.65)],
            "Fraud":      [("IPC_420", 0.93), ("IPC_468", 0.82)],
            "Burglary":   [("IPC_457", 0.92), ("IPC_380", 0.85)],
        }
        pairs = crime_ipc_map.get(crime_type, [("IPC_379", 0.80)])
        sections = [s for s, _ in pairs]
        probs = {s: p for s, p in pairs}
        return sections, probs
