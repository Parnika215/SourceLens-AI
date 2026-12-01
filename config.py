
from pathlib import Path

# Project root
BASE_DIR = Path(__file__).resolve().parent

# Storage directories
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma_db"

# Create directories if they don't exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# Ollama settings
OLLAMA_BASE_URL = "http://localhost:11434"

LLM_MODEL = "qwen2.5:3b"
EMBEDDING_MODEL = "nomic-embed-text"

# ChromaDB settings
COLLECTION_NAME = "sourcelens_knowledge"

# RAG settings
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 5

# Upload limits
MAX_FILE_SIZE_MB = 20

SUPPORTED_EXTENSIONS = [
    ".pdf",
    ".docx",
    ".txt",
    ".md",
    ".csv"
]
