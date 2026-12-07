

<div align="center">

# ⚖️ Indian Law RAG Assistant

**Ask questions about Indian law in English or Hinglish and get answers grounded in the actual legal text, with Article/Section and page citations.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Gradio](https://img.shields.io/badge/UI-Gradio-F97316?logo=gradio&logoColor=white)
![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-6C47FF)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-4285F4?logo=google&logoColor=white)
![HF Spaces](https://img.shields.io/badge/Deploy-Hugging%20Face%20Spaces-FFD21E?logo=huggingface&logoColor=black)

[🚀 Live Demo](https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME) · [🐛 Report Bug](../../issues) · [💡 Request Feature](../../issues)

</div>

---

## 📑 Table of Contents

- [✨ Features](#-features)
- [💬 Example Questions](#-example-questions)
- [🏗️ How It Works](#️-how-it-works)
- [🧰 Tech Stack](#-tech-stack)
- [📁 Project Structure](#-project-structure)
- [⚡ Quick Start](#-quick-start)
- [☁️ Deploy on Hugging Face Spaces](#️-deploy-on-hugging-face-spaces)
- [⚙️ Configuration](#️-configuration)
- [🛠️ Troubleshooting](#️-troubleshooting)
- [❓ FAQ](#-faq)
- [🗺️ Roadmap](#️-roadmap)
- [⚠️ Disclaimer](#️-disclaimer)

---

## ✨ Features

| Feature | Description |
|---|---|
| 📚 **Grounded answers** | The model answers only from the retrieved legal text. If the answer is not in the documents, it says so instead of guessing. |
| 📌 **Exact citations** | Every answer lists the Articles, Sections, source file and page numbers it used. |
| 🗣️ **English + Hinglish** | Ask in either language. The answer matches your language. |
| 🎚️ **Adjustable retrieval** | A Top-K slider (2 to 8) controls how many law chunks are used as context. |
| 💾 **Persistent index** | The ChromaDB index is built once and reused on later runs. |
| 🔐 **Safe by design** | The API key is read from environment variables and is never hardcoded or committed. |

---

## 💬 Example Questions

Try these once your PDFs are indexed:

```text
What are the fundamental rights against arrest and detention?
Police bina warrant arrest kar sakti hai kya?
What does Article 21 of the Constitution protect?
Gireftari ke baad mere kya rights hain?
What is the punishment for theft under the BNS?
```

> 💡 **Tip:** If the answer is missing or weak, increase **Top-K** to 6 or 8 so more context reaches the model.

---

## 🏗️ How It Works

```mermaid
flowchart LR
    A[📄 Law PDFs in data/] --> B[✂️ pypdf + chunking<br/>size 1200, overlap 200]
    B --> C[🧠 BAAI/bge-small-en-v1.5<br/>embeddings]
    C --> D[(🗄️ ChromaDB<br/>law_chroma_db)]
    E[🙋 User question] --> F[🔎 Embed query + Top-K search]
    D --> F
    F --> G[🤖 Gemini<br/>answers from context only]
    G --> H[📌 Answer + Retrieved Sources]
    H --> I[🖥️ Gradio UI]
```

<details>
<summary><b>📖 Step-by-step breakdown (click to expand)</b></summary>

1. **Ingest:** every PDF in `data/` is read page by page with `pypdf`. Text is cleaned and split into 1200-character chunks with 200 characters of overlap, so a sentence cut at a boundary still appears in the next chunk.
2. **Embed:** each chunk is converted into a vector using `BAAI/bge-small-en-v1.5`.
3. **Store:** vectors, text and metadata (`source`, `page`) are saved in a persistent ChromaDB collection named `indian_law`.
4. **Retrieve:** your question is embedded the same way and the Top-K most similar chunks are fetched.
5. **Generate:** Gemini receives the chunks plus strict instructions: use only this context, cite Articles/Sections/pages, match the user's language, and add a disclaimer.
6. **Respond:** the answer is shown with a **Retrieved Sources** list so you can verify it.

</details>

<details>
<summary><b>🧠 Why chunk overlap?</b></summary>

Legal sentences are long and often span page or chunk boundaries. A 200-character overlap keeps context intact so a retrieved chunk rarely starts or ends in the middle of an important clause.

</details>

---

## 🧰 Tech Stack

| Layer | Tool |
|---|---|
| UI | [Gradio](https://www.gradio.app/) |
| PDF parsing | [pypdf](https://pypdf.readthedocs.io/) |
| Embeddings | [sentence-transformers](https://www.sbert.net/) (`BAAI/bge-small-en-v1.5`) |
| Vector DB | [ChromaDB](https://www.trychroma.com/) |
| LLM | [Google Gemini](https://ai.google.dev/) via `google-genai` |
| Hosting | [Hugging Face Spaces](https://huggingface.co/spaces) |

---

## 📁 Project Structure

```text
.
├── app.py                         # Gradio UI and Hugging Face Spaces entry point
├── rag/
│   ├── __init__.py
│   ├── config.py                  # Model names, chunking constants, API key lookup
│   ├── ingest.py                  # PDF chunking, embeddings, ChromaDB build/load
│   └── query.py                   # ask_lawyer(): retrieval + Gemini generation
├── data/                          # Put your Indian law PDFs here
├── notebooks/indian_law_rag.ipynb # Original Colab notebook (API key removed)
├── requirements.txt
├── .env.example                   # Template for your API key
└── .gitignore
```

---

## ⚡ Quick Start

### 1️⃣ Clone and set up the environment

```bash
git clone https://github.com/YOUR_USERNAME/indian-law-rag.git
cd indian-law-rag

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Add your Gemini API key

Get a free key from [Google AI Studio](https://aistudio.google.com/apikey), then:

```bash
# macOS / Linux
cp .env.example .env
# Windows PowerShell
Copy-Item .env.example .env
```

Open `.env` and set:

```env
GEMINI_API_KEY=your_key_here
```

> 🔒 `.env` is listed in `.gitignore`, so it will not be pushed to GitHub.

### 4️⃣ Add law PDFs

Place `.pdf` files (Constitution of India, BNS/IPC, BNSS/CrPC, etc.) inside `data/`.

### 5️⃣ Run

```bash
python app.py
```

Open the local URL shown in the terminal (usually `http://127.0.0.1:7860`).

On the first query the app builds `./law_chroma_db` from `data/` and reuses it later. To pre-build the index:

```bash
python -m rag.ingest
```

> ♻️ **Added or changed PDFs?** Delete the `law_chroma_db/` folder and run again so the index is rebuilt.

---

## ☁️ Deploy on Hugging Face Spaces

1. Create a new Space at [huggingface.co/new-space](https://huggingface.co/new-space) and choose the **Gradio** SDK.
2. Add the Space as a git remote and push:

   ```bash
   git remote add space https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   git push space main
   ```

3. In the Space go to **Settings → Variables and secrets → New secret**:
   - **Name:** `GEMINI_API_KEY`
   - **Value:** your Gemini API key
4. Wait for the build to finish. The Space starts `app.py` automatically.

> 📦 **PDFs on Spaces:** the Space disk is ephemeral. Commit your PDFs in `data/` (use Git LFS for large files) so the index is rebuilt on every restart.

---

## ⚙️ Configuration

Defaults live in `rag/config.py`.

| Setting | Default | Meaning |
|---|---|---|
| `chunk_size` | `1200` | Characters per chunk |
| `overlap` | `200` | Characters shared between neighbouring chunks |
| Embedding model | `BAAI/bge-small-en-v1.5` | Used for both chunks and queries |
| Chroma path | `./law_chroma_db` | Where the index is stored |
| Collection name | `indian_law` | ChromaDB collection |
| `top_k` | `4` (UI range 2 to 8) | Chunks sent to the LLM |
| `GEMINI_API_KEY` | from environment | Required |

---

## 🛠️ Troubleshooting

<details>
<summary><b>❌ "GEMINI_API_KEY is missing"</b></summary>

Check that `.env` exists in the project root, the line is `GEMINI_API_KEY=...` with no quotes or spaces, and you restarted the app. On Spaces, add it as a secret instead.

</details>

<details>
<summary><b>📭 "No PDFs found" message in the UI</b></summary>

Put at least one `.pdf` in `data/` and delete `law_chroma_db/` so the index is rebuilt.

</details>

<details>
<summary><b>🧾 Answers say "not enough information"</b></summary>

The relevant law is probably not in your PDFs, or the PDF is scanned (image only) so no text could be extracted. Scanned PDFs need OCR first.

</details>

<details>
<summary><b>🐢 First run is slow</b></summary>

The embedding model downloads once and the index is built from scratch. Later runs reuse both.

</details>

<details>
<summary><b>🔑 I accidentally committed my API key</b></summary>

Regenerate the key in Google AI Studio immediately, then remove it from git history. Before every push run `git grep -i "AIza"` to be safe.

</details>

---

## ❓ FAQ

**Does it work offline?** Embeddings and retrieval run locally, but answers need the Gemini API, so you need internet.

**Can I add other languages?** The embedding model is English-focused. For Hindi legal text, swap in a multilingual model such as `BAAI/bge-m3` in `config.py` and rebuild the index.

**Is it a replacement for a lawyer?** No. See the disclaimer below.

---

## 🗺️ Roadmap

- [ ] Chat history and follow-up questions
- [ ] Multilingual embeddings for Hindi legal text
- [ ] Section-aware chunking (split by Article/Section, not characters)
- [ ] Hybrid search (BM25 + vectors) and reranking
- [ ] OCR support for scanned PDFs
- [ ] Evaluation set to measure answer accuracy

---

## ⚠️ Disclaimer

This application provides AI-generated legal information derived from the uploaded documents, for educational and informational purposes only. **It does not constitute legal advice** and does not create a lawyer-client relationship. Laws change and AI can make mistakes. Always verify against the official text and consult a qualified legal professional for specific matters.

---

<div align="center">

Made with ❤️ for making Indian law easier to understand.

⭐ If this helped you, star the repo!

</div>
