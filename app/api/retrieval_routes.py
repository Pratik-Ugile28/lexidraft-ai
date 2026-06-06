
from fastapi import APIRouter, HTTPException
from app.retrieval.retriever import retrieve_chunks
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.get("/retrieve")
def retrieve(query: str):
    if not query or not query.strip():
        logger.warning("Empty retrieval query")
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    try:
        logger.info("Retrieving evidence for query: %s", query)
        results = retrieve_chunks(query)
        return {
            "query": query,
            "results": results
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Retrieval failed for query: %s", query)
        raise HTTPException(status_code=500, detail=str(exc))
