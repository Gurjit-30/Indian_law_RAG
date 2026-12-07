---
title: Indian Law RAG Assistant
emoji: ⚖️
sdk: gradio
app_file: app.py
pinned: false
---

# Indian Law RAG Assistant

A Retrieval-Augmented Generation (RAG) assistant for Indian legal documents. Upload or place Indian law PDFs (e.g., the Constitution of India, BNS/IPC, BNSS/CrPC) in `data/`, and ask questions in English or Hinglish to get grounded answers with exact Article/Section and page citations.

## Architecture

```text
+-------------------+     +------------------------+     +--------------------+
|   PDFs in data/   | --> | pypdf + Text Chunking  | --> | BAAI/bge-small-    |
|                   |     | (size=1200, ovlp=200)  |     | en-v1.5 Embeddings |
+-------------------+     +------------------------+     +--------------------+
                                                                   |
                                                                   v
+-------------------+     +------------------------+     +--------------------+
|   Gradio Web UI   | <-- |   Gemini 2.5 Flash     | <-- | ChromaDB Persistent|
|     (app.py)      |     |  Grounded Answer +     |     | (./law_chroma_db)  |
|                   |     |  Source Citations      |     |                    |
+-------------------+     +------------------------+     +--------------------+
```

## Project Structure

```text
.
├── app.py                        # Gradio UI and Hugging Face Spaces entry point
├── rag/
│   ├── __init__.py
│   ├── config.py                 # Model names, chunking constants, and API key lookup
│   ├── ingest.py                 # PDF chunking, embeddings, and ChromaDB index build/load
│   └── query.py                  # ask_lawyer() retrieval and Gemini generation
├── data/                         # Place Indian law PDF files here
├── notebooks/indian_law_rag.ipynb # Original Colab notebook (API key removed)
├── requirements.txt
├── .env.example
└── .gitignore
```

## Local Setup & Run

1. **Clone the repository and create a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your Gemini API key:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set `GEMINI_API_KEY` to your key from [Google AI Studio](https://aistudio.google.com/apikey).

4. **Add Indian Law PDFs:**
   Place your `.pdf` files inside the `data/` directory.

5. **Run the app:**
   ```bash
   python app.py
   ```
   On first query, the app lazily builds `./law_chroma_db` from `data/` if it does not already exist, then reuses the persisted index on subsequent runs. You can also pre-build the index manually with:
   ```bash
   python -m rag.ingest
   ```

## Deploying to Hugging Face Spaces

1. Create a new Space on Hugging Face with the **Gradio** SDK.
2. Push this repository (including your PDFs in `data/` if you want them indexed automatically on the Space) to your Space's Git remote.
3. In your Hugging Face Space, go to **Settings -> Variables and secrets -> New secret** and add:
   - **Name:** `GEMINI_API_KEY`
   - **Value:** your Gemini API key
4. Wait for the Space to build and start `app.py`.

## Disclaimer

This application provides AI-generated legal information derived strictly from the uploaded documents for educational and informational purposes only. **It does not constitute formal legal advice**, nor does it establish a lawyer-client relationship. Always consult a qualified legal professional for advice regarding specific legal matters.
