
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.ocr.pdf_handler import save_upload
from app.ocr.extract_text import extract_text_from_pdf
from app.ocr.ocr_store import save_ocr_output
from app.processing.chunker import chunk_text
from app.embeddings.vector_store import store_chunks
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        logger.warning("Upload request missing filename")
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename.")

    try:
        logger.info("Uploading document %s", file.filename)
        path = await save_upload(file)
        pages, confidence = extract_text_from_pdf(path)

        if not pages:
            logger.warning("OCR produced no pages for %s", file.filename)
            raise HTTPException(status_code=422, detail="OCR failed to extract any text from the document.")

        save_ocr_output(file.filename, pages, confidence)

        chunks = chunk_text(pages, file.filename)
        store_chunks(chunks)

        logger.info("Upload completed for %s (%d chunks)", file.filename, len(chunks))
        return {
            "filename": file.filename,
            "confidence": confidence,
            "pages": pages,
            "chunks": len(chunks)
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Upload failed for %s", file.filename if file else "unknown")
        raise HTTPException(status_code=500, detail=str(exc))
