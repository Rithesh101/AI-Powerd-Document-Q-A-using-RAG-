import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma"

COLLECTION_NAME = "enterprise_knowledge"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:8b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

CHUNK_SIZE_TOKENS = 500
CHUNK_OVERLAP_TOKENS = 75
TOP_K = 3

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}


def ensure_directories():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
