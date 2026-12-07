"""Configuration constants and environment helpers for the Indian Law RAG pipeline."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DATA_DIR: Path = Path("data")
CHROMA_DIR: str = "./law_chroma_db"
COLLECTION_NAME: str = "indian_law"

CHUNK_SIZE: int = 1200
CHUNK_OVERLAP: int = 200
MIN_PAGE_TEXT_LEN: int = 50

EMBED_MODEL_NAME: str = "BAAI/bge-small-en-v1.5"
EMBED_BATCH_SIZE: int = 64
CHROMA_BATCH_LIMIT: int = 5000

GEMINI_MODEL_NAME: str = "gemini-3.5-flash-lite"


def get_gemini_api_key() -> str:
    """Return the GEMINI_API_KEY from the environment or raise a clear error."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "PASTE_YOUR_GEMINI_API_KEY_HERE":
        raise EnvironmentError(
            "GEMINI_API_KEY is missing. Set it in a local .env file or under "
            "Settings -> Secrets in Hugging Face Spaces."
        )
    return api_key
