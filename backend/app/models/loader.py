"""
Model Registry — loads and caches all ML models at startup.
Each model is loaded once and reused across requests.
"""

import os
import pickle
from pathlib import Path
from loguru import logger
import torch

from app.core.config import settings


class ModelRegistry:
    """
    Central registry for all 5 pipeline models.
    Models are loaded lazily or eagerly depending on memory constraints.
    """

    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {self.device}")

        # Phase 1 — Summarizer
        self.summarizer = None

        # Phase 2 — Classifier
        self.classifier_tokenizer = None
        self.classifier_model = None
        self.crime_labels = settings.CRIME_CATEGORIES

        # Phase 3 — Retriever
        self.retriever = None
        self.faiss_index = None
        self.case_store = []   # In-memory case store; replace with DB in production

        # Phase 4 — Priority
        self.priority_model = None
        self.priority_encoder = None

        # Phase 5 — IPC Multi-label
        self.ipc_tokenizer = None
        self.ipc_model = None
        self.ipc_labels = settings.IPC_SECTIONS

        self._loaded = {}

    async def load_all(self):
        """Load all models. Called once at app startup."""
        await self._load_summarizer()
        await self._load_classifier()
        await self._load_retriever()
        await self._load_priority_model()
        await self._load_ipc_model()
        await self._build_or_load_faiss_index()

    # ─────────────────────────────────────
    #  PHASE 1 — SUMMARIZER
    # ─────────────────────────────────────
    async def _load_summarizer(self):
        from transformers import pipeline
        logger.info("Loading summarizer (BART)...")
        self.summarizer = pipeline(
            "summarization",
            model=settings.SUMMARIZER_MODEL,
            device=0 if self.device == "cuda" else -1,
            model_kwargs={"cache_dir": settings.MODEL_CACHE_DIR},
        )
        self._loaded["summarizer"] = True
        logger.info("✅ Summarizer loaded.")

    # ─────────────────────────────────────
    #  PHASE 2 — CLASSIFIER (fine-tuned BERT)
    # ─────────────────────────────────────
    async def _load_classifier(self):
        from transformers import BertTokenizer, BertForSequenceClassification

        fine_tuned_path = Path(settings.MODEL_CACHE_DIR) / "classifier_finetuned"

        if fine_tuned_path.exists():
            logger.info("Loading fine-tuned classifier from local checkpoint...")
            model_path = str(fine_tuned_path)
        else:
            logger.warning(
                "Fine-tuned classifier not found. Loading base BERT. "
                "Run scripts/train_models.py to fine-tune."
            )
            model_path = settings.CLASSIFIER_MODEL

        self.classifier_tokenizer = BertTokenizer.from_pretrained(
            model_path,
            cache_dir=settings.MODEL_CACHE_DIR,
        )
        self.classifier_model = BertForSequenceClassification.from_pretrained(
            model_path,
            num_labels=len(self.crime_labels),
            cache_dir=settings.MODEL_CACHE_DIR,
        ).to(self.device)
        self.classifier_model.eval()
        self._loaded["classifier"] = True
        logger.info("✅ Classifier loaded.")

    # ─────────────────────────────────────
    #  PHASE 3 — RETRIEVER (SentenceTransformer)
    # ─────────────────────────────────────
    async def _load_retriever(self):
        from sentence_transformers import SentenceTransformer
        logger.info("Loading SentenceTransformer retriever...")
        self.retriever = SentenceTransformer(
            settings.RETRIEVER_MODEL,
            cache_folder=settings.MODEL_CACHE_DIR,
        )
        self._loaded["retriever"] = True
        logger.info("✅ Retriever loaded.")

    # ─────────────────────────────────────
    #  PHASE 4 — PRIORITY (Decision Tree)
    # ─────────────────────────────────────
    async def _load_priority_model(self):
        model_path = Path(settings.MODEL_CACHE_DIR) / "priority_model.pkl"
        encoder_path = Path(settings.MODEL_CACHE_DIR) / "priority_encoder.pkl"

        if model_path.exists() and encoder_path.exists():
            logger.info("Loading trained priority model from disk...")
            with open(model_path, "rb") as f:
                self.priority_model = pickle.load(f)
            with open(encoder_path, "rb") as f:
                self.priority_encoder = pickle.load(f)
        else:
            logger.warning(
                "Priority model not found. Will use rule-based fallback. "
                "Run scripts/train_models.py to train."
            )
            self.priority_model = None

        self._loaded["priority"] = True
        logger.info("✅ Priority model ready.")

    # ─────────────────────────────────────
    #  PHASE 5 — IPC MULTI-LABEL BERT
    # ─────────────────────────────────────
    async def _load_ipc_model(self):
        from transformers import BertTokenizer, BertForSequenceClassification

        fine_tuned_path = Path(settings.MODEL_CACHE_DIR) / "ipc_model_finetuned"

        if fine_tuned_path.exists():
            logger.info("Loading fine-tuned IPC model from local checkpoint...")
            model_path = str(fine_tuned_path)
        else:
            logger.warning(
                "Fine-tuned IPC model not found. Loading base BERT for IPC prediction. "
                "Run scripts/train_models.py to fine-tune."
            )
            model_path = "bert-base-uncased"

        self.ipc_tokenizer = BertTokenizer.from_pretrained(
            model_path,
            cache_dir=settings.MODEL_CACHE_DIR,
        )
        self.ipc_model = BertForSequenceClassification.from_pretrained(
            model_path,
            num_labels=len(self.ipc_labels),
            cache_dir=settings.MODEL_CACHE_DIR,
        ).to(self.device)
        self.ipc_model.eval()
        self._loaded["ipc"] = True
        logger.info("✅ IPC model loaded.")

    # ─────────────────────────────────────
    #  FAISS VECTOR INDEX
    # ─────────────────────────────────────
    async def _build_or_load_faiss_index(self):
        import faiss
        import json

        index_path = Path(settings.FAISS_INDEX_PATH) / "cases.index"
        store_path = Path(settings.FAISS_INDEX_PATH) / "case_store.json"

        if index_path.exists() and store_path.exists():
            logger.info("Loading existing FAISS index...")
            self.faiss_index = faiss.read_index(str(index_path))
            with open(store_path, "r") as f:
                self.case_store = json.load(f)
            logger.info(f"✅ FAISS index loaded with {len(self.case_store)} cases.")
        else:
            logger.warning(
                "No FAISS index found. Similar case retrieval will return empty results. "
                "Run scripts/train_models.py --build-index to populate."
            )
            # Create empty index (384 dims = all-MiniLM-L6-v2 embedding size)
            self.faiss_index = faiss.IndexFlatIP(384)
            self.case_store = []

        self._loaded["faiss"] = True

    def status(self) -> dict:
        return {k: "loaded" if v else "not loaded" for k, v in self._loaded.items()}
