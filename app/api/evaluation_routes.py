from fastapi import APIRouter, HTTPException
from app.evaluation.ocr_eval import evaluate_ocr
from app.evaluation.rag_eval import evaluate_rag
from app.evaluation.grounding_eval import evaluate_grounding
from app.retrieval.retriever import retrieve_chunks
from app.generation.generator import generate_summary
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/evaluate")

@router.get("/ocr")
def ocr_quality(confidence: float):
    logger.info("Evaluating OCR confidence: %s", confidence)
    return evaluate_ocr(confidence)

@router.get("/retrieval")
def retrieval_quality(query: str):
    if not query or not query.strip():
        logger.warning("Empty retrieval evaluation query")
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    try:
        logger.info("Evaluating retrieval for query: %s", query)
        evidence = retrieve_chunks(query)
        return evaluate_rag(evidence)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Retrieval evaluation failed for query: %s", query)
        raise HTTPException(status_code=500, detail=str(exc))

@router.get("/grounding")
def grounding_quality(query: str):
    if not query or not query.strip():
        logger.warning("Empty grounding evaluation query")
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    try:
        logger.info("Evaluating grounding for query: %s", query)
        evidence = retrieve_chunks(query)
        summary = generate_summary(query, evidence)
        return evaluate_grounding(summary.get("structured"))
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Grounding evaluation failed for query: %s", query)
        raise HTTPException(status_code=500, detail=str(exc))
