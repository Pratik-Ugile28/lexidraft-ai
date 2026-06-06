from fastapi import APIRouter, HTTPException
from app.ocr.ocr_store import load_ocr_output
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.get("/ocr")
def read_ocr(filename: str):
    if not filename or not filename.strip():
        logger.warning("Empty OCR filename request")
        raise HTTPException(status_code=400, detail="Filename must not be empty.")

    ocr_data = load_ocr_output(filename)
    if ocr_data is None:
        logger.warning("OCR data not found for filename: %s", filename)
        raise HTTPException(status_code=404, detail="OCR data not found for the provided filename.")

    logger.info("Loaded OCR data for filename: %s", filename)
    return ocr_data
