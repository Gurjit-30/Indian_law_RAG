"""RAG query pipeline: semantic retrieval from ChromaDB and grounded Gemini generation."""

from google import genai

from rag.config import GEMINI_MODEL_NAME, get_gemini_api_key
from rag.ingest import get_chroma_collection, get_embed_model

_client: genai.Client | None = None


def _get_genai_client() -> genai.Client:
    """Lazily initialize and cache the Gemini API client."""
    global _client
    if _client is None:
        _client = genai.Client(api_key=get_gemini_api_key())
    return _client


def ask_lawyer(query: str, top_k: int = 4) -> str:
    """Retrieve relevant Indian law chunks and generate a grounded answer with citations."""
    client = _get_genai_client()

    collection = get_chroma_collection()
    if collection is None:
        return (
            "No legal PDF documents were found in the `data/` directory, and no "
            "existing Chroma index was found. Please add Indian law PDF files to "
            "`data/` and try again."
        )

    embed_model = get_embed_model()
    q_emb = embed_model.encode([query]).tolist()
    results = collection.query(query_embeddings=q_emb, n_results=top_k)

    docs = results["documents"][0] if results.get("documents") else []
    metas = results["metadatas"][0] if results.get("metadatas") else []

    if not docs:
        return "No relevant passages were found in the indexed legal documents."

    context_blocks: list[str] = []
    citations: list[str] = []
    for doc, meta in zip(docs, metas):
        tag = f"{meta['source']} (Page {meta['page']})"
        context_blocks.append(f"[{tag}]: {doc}")
        if tag not in citations:
            citations.append(tag)

    context_str = "\n\n".join(context_blocks)

    prompt = f"""You are an Indian Legal Assistant. Answer the user's question strictly using ONLY the provided Indian Law context below.
Cite the exact Articles, Sections, and source page numbers mentioned in the context.
Explain clearly in simple language (match the user's language - English or Hinglish).
If the answer is not found in the context, clearly say you do not have enough information in the uploaded legal documents.
End with a short disclaimer that this is AI legal information, not formal legal counsel.

--- LEGAL CONTEXT ---
{context_str}
---------------------

User Question: {query}"""

    response = client.models.generate_content(
        model=GEMINI_MODEL_NAME,
        contents=prompt,
    )
    sources_text = "\n".join(f"- {c}" for c in citations)
    return f"{response.text}\n\n**Retrieved Sources:**\n{sources_text}"
