
# LexiDraft AI

AI-powered document workflow system for document ingestion, OCR, semantic retrieval, grounded Gemini generation, edit learning, and evaluation.

## Features
- Upload scanned or printed PDFs/images
- OCR + OpenCV preprocessing with row-aware table reconstruction and watermark noise filtering
- Chunking with metadata and ChromaDB embedding storage
- Semantic retrieval with optional per-document filtering and evidence attribution
- Grounded summary generation using Gemini (`gemini-2.5-flash` by default)
- Operator edit learning and adaptive prompt preferences
- Guided Streamlit UI (`1. Upload Document`, `2. Ask & Summarize`, `3. Review & Teach`, `Advanced: Evaluation`)

## Requirements
- Python 3.11+
- `pip install -r requirements.txt`

## Setup
1. Copy `.env.example` to `.env`
2. Add your Gemini API key in `.env`:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```
3. Optionally set a supported Gemini text model in `.env`:
   ```
   GEMINI_MODEL=gemini-2.5-flash
   ```
4. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

## Run
Start both the FastAPI backend and Streamlit UI with one command:
```bash
python run.py
```
*(Supports `--host`, `--backend-port`, `--ui-port`, and `--reload`.)*

Or run them separately in two terminals:
1. Start the backend:
   ```bash
   uvicorn main:app --reload
   ```
2. Start the UI:
   ```bash
   streamlit run ui/app.py
   ```
3. Open the Streamlit UI in your browser (`http://localhost:8501`).

## Tests
Run tests from the repository root using the active Python interpreter:
```bash
cd ".../lexidraft-ai"
python -m pytest -q
```

This ensures the local `app` package is discovered correctly.

## API Endpoints
- `POST /upload` — upload a PDF/image and extract OCR text
- `GET /retrieve?query=...&source_document=...` — retrieve evidence chunks for a query (optionally filtered by filename)
- `GET /generate?query=...&source_document=...` — generate a grounded summary from retrieved evidence (optionally filtered by filename)
- `POST /learn` — submit original and edited drafts to learn preferences
- `GET /ocr?filename=...` — fetch stored OCR output for an uploaded document
- `GET /evaluate/ocr?confidence=...` — evaluate OCR confidence
- `GET /evaluate/retrieval?query=...` — evaluate retrieval quality
- `GET /evaluate/grounding?query=...` — evaluate grounding quality

## Notes
- The app stores OCR outputs under `data/processed/ocr` and ChromaDB data in `chroma_db/`.
- If you see a `GEMINI_API_KEY` error, confirm `.env` is present and loaded.
- Use the **Look up a previously uploaded document** section in **1. Upload Document** to inspect stored OCR results by filename.

## Development
- The project is intentionally modular: OCR, retrieval, generation, learning, and evaluation are separated into their own modules.
- Error handling and logging are included in backend routes to surface clear diagnostic messages.
