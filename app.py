"""Gradio web interface and Hugging Face Spaces entry point for the Indian Law RAG Assistant."""

from pathlib import Path

import gradio as gr

try:
    import spaces
except ImportError:

    class _SpacesFallback:
        @staticmethod
        def GPU(fn):
            return fn

    spaces = _SpacesFallback()

from rag.config import CHROMA_DIR, DATA_DIR
from rag.query import ask_lawyer


@spaces.GPU
def _zero_gpu_placeholder() -> None:
    """Register a @spaces.GPU function so ZeroGPU Spaces pass startup checks."""
    pass


def _startup_notice() -> str:
    """Return a helpful status note if neither an index nor source PDFs exist yet."""
    has_pdfs = DATA_DIR.exists() and any(
        p.suffix.lower() == ".pdf" for p in DATA_DIR.iterdir() if p.is_file()
    )
    chroma_path = Path(CHROMA_DIR)
    has_chroma = chroma_path.exists() and any(chroma_path.iterdir())
    if not has_pdfs and not has_chroma:
        return (
            "Ask questions about Indian law in English or Hinglish.\n\n"
            "**Note:** No PDF files found in `data/` and no existing `./law_chroma_db` index. "
            "Add Indian law PDFs to `data/` before querying."
        )
    return "Ask questions about Indian law in English or Hinglish. Answers are grounded strictly in the indexed legal PDFs with page citations."


def chat_fn(query: str, top_k: int) -> str:
    """Handle Gradio query submissions with input validation and graceful error reporting."""
    if not query or not query.strip():
        return "Please enter a legal question."
    try:
        return ask_lawyer(query.strip(), top_k=int(top_k))
    except EnvironmentError as exc:
        return f"**Configuration Error:** {exc}"
    except Exception as exc:
        return f"**Error:** {exc}"


demo = gr.Interface(
    fn=chat_fn,
    inputs=[
        gr.Textbox(
            lines=3,
            placeholder="e.g. Police bina warrant arrest kar sakti hai kya?",
            label="Your Legal Question",
        ),
        gr.Slider(2, 8, value=4, step=1, label="Top-K Law Chunks"),
    ],
    outputs=gr.Markdown(label="Legal Response & Citations"),
    title="Indian Law RAG Assistant",
    description=_startup_notice(),
)

if __name__ == "__main__":
    demo.launch()
