
import logging

from fastapi import FastAPI
from app.api.upload_routes import router as upload_router
from app.api.retrieval_routes import router as retrieval_router
from app.api.generation_routes import router as generation_router
from app.api.learning_routes import router as learning_router
from app.api.evaluation_routes import router as evaluation_router
from app.api.ocr_routes import router as ocr_router

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)

app = FastAPI(title="LexiDraft AI")

app.include_router(upload_router)
app.include_router(retrieval_router)
app.include_router(generation_router)
app.include_router(learning_router)
app.include_router(evaluation_router)
app.include_router(ocr_router)

@app.get("/")
def home():
    return {"message": "LexiDraft AI Running"}
