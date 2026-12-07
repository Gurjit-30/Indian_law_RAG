"""PDF ingestion, chunking, embedding, and ChromaDB index management."""

import os
import re
from pathlib import Path
from typing import Any

import chromadb
from chromadb.api.models.Collection import Collection
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from rag.config import (
    CHROMA_BATCH_LIMIT,
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    DATA_DIR,
    EMBED_BATCH_SIZE,
    EMBED_MODEL_NAME,
    MIN_PAGE_TEXT_LEN,
)

_embed_model: SentenceTransformer | None = None
_collection: Collection | None = None


def get_embed_model() -> SentenceTransformer:
    """Lazily load and cache the sentence-transformers embedding model on CPU."""
    global _embed_model
    if _embed_model is None:
        _embed_model = SentenceTransformer(EMBED_MODEL_NAME, device="cpu")
    return _embed_model


def load_and_chunk_pdfs(
    folder: str | Path = DATA_DIR,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    """Extract text per page from PDFs in `folder` and split into overlapping chunks."""
    folder_path = Path(folder)
    if not folder_path.exists():
        return []

    chunks: list[dict[str, Any]] = []
    for fname in sorted(os.listdir(folder_path)):
        if not fname.lower().endswith(".pdf"):
            continue
        reader = PdfReader(str(folder_path / fname))
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = re.sub(r"\s+", " ", text).strip()
            if len(text) < MIN_PAGE_TEXT_LEN:
                continue
            start = 0
            while start < len(text):
                end = start + chunk_size
                chunk_text = text[start:end]
                chunks.append(
                    {
                        "text": chunk_text,
                        "source": fname,
                        "page": page_num,
                    }
                )
                start += chunk_size - overlap
    return chunks


def get_chroma_collection(
    data_dir: str | Path = DATA_DIR,
    chroma_dir: str = CHROMA_DIR,
    collection_name: str = COLLECTION_NAME,
) -> Collection | None:
    """Load an existing non-empty Chroma collection or build it lazily from `data_dir` PDFs.

    Returns None if no persistent index exists and no PDFs are available in `data_dir`.
    """
    global _collection
    if _collection is not None:
        return _collection

    chroma_path = Path(chroma_dir)
    if chroma_path.exists() and any(chroma_path.iterdir()):
        chroma_client = chromadb.PersistentClient(path=str(chroma_path))
        try:
            existing = chroma_client.get_collection(name=collection_name)
            if existing.count() > 0:
                _collection = existing
                return _collection
        except Exception:
            pass

    chunks = load_and_chunk_pdfs(folder=data_dir)
    if not chunks:
        return None

    chroma_client = chromadb.PersistentClient(path=str(chroma_path))

    try:
        chroma_client.delete_collection(name=collection_name)
    except Exception:
        pass

    collection = chroma_client.create_collection(name=collection_name)
    embed_model = get_embed_model()

    texts = [c["text"] for c in chunks]
    metadatas = [{"source": c["source"], "page": c["page"]} for c in chunks]
    ids = [f"doc_{i}" for i in range(len(chunks))]

    embeddings = embed_model.encode(
        texts, batch_size=EMBED_BATCH_SIZE, show_progress_bar=True
    ).tolist()

    for i in range(0, len(texts), CHROMA_BATCH_LIMIT):
        collection.add(
            documents=texts[i : i + CHROMA_BATCH_LIMIT],
            embeddings=embeddings[i : i + CHROMA_BATCH_LIMIT],
            metadatas=metadatas[i : i + CHROMA_BATCH_LIMIT],
            ids=ids[i : i + CHROMA_BATCH_LIMIT],
        )

    _collection = collection
    return _collection


if __name__ == "__main__":
    col = get_chroma_collection()
    if col is None:
        print(f"No PDFs found in '{DATA_DIR}'. Add PDF files and try again.")
    else:
        print(f"ChromaDB ready! Total records: {col.count()}")
