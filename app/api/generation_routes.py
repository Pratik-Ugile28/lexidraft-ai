
from fastapi import APIRouter, HTTPException
from app.retrieval.retriever import retrieve_chunks
from app.generation.generator import generate_summary
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.get("/generate")
def generate(query: str, source_document: str | None = None):
    if not query or not query.strip():
        logger.warning("Empty generation query")
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    try:
        logger.info("Generating summary for query: %s (doc=%s)", query, source_document)
        evidence = retrieve_chunks(query, source_document=source_document)
        summary = generate_summary(query, evidence)

        return {
            "query": query,
            "summary": summary,
            "evidence": evidence
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Generation failed for query: %s", query)
        raise HTTPException(status_code=500, detail=str(exc))
