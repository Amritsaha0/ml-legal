"""
Application configuration — reads from .env file
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "ML Legal Decision Support System"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/legal_db"

    # Models
    MODEL_CACHE_DIR: str = "./model_cache"
    FAISS_INDEX_PATH: str = "./faiss_index"

    # Model names (HuggingFace hub IDs)
    SUMMARIZER_MODEL: str = "facebook/bart-large-cnn"
    CLASSIFIER_MODEL: str = "bert-base-uncased"        # fine-tuned checkpoint saved here after training
    RETRIEVER_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Crime categories
    CRIME_CATEGORIES: List[str] = ["Theft", "Assault", "Cybercrime", "Fraud", "Burglary"]

    # IPC sections per crime (multi-label)
    IPC_SECTIONS: List[str] = [
        "IPC_379", "IPC_380", "IPC_381",        # Theft
        "IPC_323", "IPC_324", "IPC_325", "IPC_326",  # Assault
        "IPC_420", "IPC_468", "IPC_471",        # Fraud / Cybercrime
        "IPC_66",  "IPC_66C", "IPC_66D",        # IT Act / Cybercrime
        "IPC_457", "IPC_458", "IPC_459", "IPC_460",  # Burglary
    ]

    # Priority levels
    PRIORITY_LEVELS: List[str] = ["LOW", "MEDIUM", "HIGH"]

    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
    ]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Ensure cache directories exist
os.makedirs(settings.MODEL_CACHE_DIR, exist_ok=True)
os.makedirs(settings.FAISS_INDEX_PATH, exist_ok=True)
