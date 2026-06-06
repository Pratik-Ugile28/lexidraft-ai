
from fastapi import APIRouter, HTTPException, Body
from app.learning.edit_capture import save_edit
from app.learning.edit_analyzer import analyze_edit
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.post("/learn")
def learn(original: str = Body(...), edited: str = Body(...)):
    if not original or not edited:
        logger.warning("Empty learn payload")
        raise HTTPException(status_code=400, detail="Both original and edited drafts are required.")

    try:
        analysis = analyze_edit(original, edited)
        saved = save_edit(original, edited, analysis=analysis)

        logger.info("Learned preferences from edit at %s", saved.get("timestamp"))
        return {
            "saved": {
                "timestamp": saved.get("timestamp"),
                "original_length": len(original),
                "edited_length": len(edited)
            },
            "analysis": analysis
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Learning failed")
        raise HTTPException(status_code=500, detail=str(exc))
