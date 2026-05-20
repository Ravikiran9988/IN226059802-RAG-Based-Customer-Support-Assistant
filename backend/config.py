from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
VECTOR_DB_DIR = BASE_DIR / "vector_db"
LOG_DIR = BASE_DIR / "logs"
VECTOR_STORE_PATH = VECTOR_DB_DIR / "faiss_store"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
DEFAULT_RETRIEVAL_COUNT = 4
GROQ_MODEL = "llama3-70b-8192"
TEMPERATURE = 0.0

load_dotenv_path = BASE_DIR / ".env"
if load_dotenv_path.exists():
    from dotenv import load_dotenv

    load_dotenv(load_dotenv_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
