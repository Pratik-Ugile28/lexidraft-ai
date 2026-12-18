---
name: lexidraft-ai
description: End-to-end document OCR, ChromaDB RAG retrieval, and grounded Gemini summarization workflow for developers and legal/operations teams. Extracts text from PDFs and images with PaddleOCR, supports per-document filtering, generates structured JSON summaries, and learns formatting preferences from user edits.
---

# LexiDraft AI

Use this skill when working with **LexiDraft AI** to extract text from PDFs/images, search indexed document chunks, generate grounded summaries with Gemini, evaluate pipeline quality, or adapt future summaries from operator edits.

## Prerequisites & Setup

1. **Python**: 3.11+
2. **Create a virtual environment and install dependencies**:
   ```bash
   python -m venv .venv
   # Activate .venv, then:
   python -m pip install -r requirements.txt
   ```
3. **Environment variables** (copy `.env.example` to `.env`):
   ```env
   GEMINI_API_KEY=your_api_key_here
   GEMINI_MODEL=gemini-2.5-flash
   ```
   *(Never commit `.env` to version control.)*

## Running the Application

Start both the FastAPI backend and Streamlit UI with one command:

```bash
python run.py
```

Optional flags: `--host` (default `127.0.0.1`), `--backend-port` (default `8000`), `--ui-port` (default `8501`), `--reload`.
Set `LEXIDRAFT_API_BASE` if the UI should target a custom backend URL.

Or run each service separately:
- Backend: `uvicorn main:app --reload`
- UI: `streamlit run ui/app.py`

## Workflow & API Endpoints

Agents can either call the FastAPI endpoints on the configured backend base URL (`LEXIDRAFT_API_BASE`) or import the underlying Python functions directly:

1. **Upload & OCR (`POST /upload` or `app.ocr.extract_text.extract_text_from_pdf`)**
   - Accepts a PDF, PNG, JPG, or JPEG file (`multipart/form-data`, field `file`).
   - Extracts embedded PDF text via PyMuPDF or runs OpenCV preprocessing (`app/ocr/preprocess.py`) + PaddleOCR (`app/ocr/extract_text.py`) with row-aware table reconstruction and post-OCR cleaning (`app/processing/cleaner.py`).
   - Saves OCR JSON to `data/processed/ocr/`, chunks text (`CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 100` in `config.py`), and stores embeddings (`all-MiniLM-L6-v2`) in ChromaDB (`chroma_db/`).

2. **Inspect Stored OCR (`GET /ocr?filename=...` or `app.ocr.ocr_store.load_ocr_output`)**
   - Returns saved OCR pages and confidence scores for a previously uploaded filename.

3. **Retrieve Evidence (`GET /retrieve?query=...&source_document=...` or `app.retrieval.retriever.retrieve_chunks`)**
   - Queries ChromaDB for top-$k$ (`TOP_K = 3`) chunks. Pass optional `source_document` to restrict results to a specific uploaded filename.

4. **Generate Structured Summary (`GET /generate?query=...&source_document=...` or `app.generation.generator.generate_summary`)**
   - Retrieves evidence chunks, loads learned preferences (`app/learning/adaptive_prompting.py`), and calls Gemini (`app/generation/generator.py`) to return JSON with:
     `case_summary`, `key_facts`, `missing_information`, `risk_indicators`, and `evidence_references`.

5. **Learn from Edits (`POST /learn` or `app.learning.edit_capture.save_edit`)**
   - Body: `{"original": "...", "edited": "..."}`
   - Analyzes differences (`app/learning/edit_analyzer.py`) and stores preferences in `data/edits/edits.jsonl` and `lexidraft.db` for future generations.

6. **Evaluate (`GET /evaluate/ocr`, `GET /evaluate/retrieval`, `GET /evaluate/grounding`)**
   - Diagnostic endpoints for OCR confidence, retrieval quality, and summary grounding.

## Verification

Run the unit test suite from the repository root:

```bash
python -m pytest -v
```
