from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import BACKEND_URL
from .logger import get_logger
from .rag_pipeline import RAGPipeline
from .vector_store import load_vector_store
from .utils import validate_question

logger = get_logger(__name__)
app = FastAPI(title="RAG Support Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[BACKEND_URL, "http://localhost:8501", "http://127.0.0.1:8501"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str
    retrieval_count: int | None = None


class AskResponse(BaseModel):
    answer: str
    sources: list[str]


@app.on_event("startup")
async def startup_event() -> None:
    try:
        vector_store = load_vector_store()
        app.state.rag_pipeline = RAGPipeline(vector_store)
        logger.info("RAG pipeline initialized successfully")
    except Exception as error:
        app.state.rag_pipeline = None
        logger.error("Failed to initialize RAG pipeline: %s", error)


@app.get("/")
def health_check() -> dict[str, str]:
    return {"message": "RAG Assistant Running"}


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest) -> dict[str, object]:
    try:
        validate_question(request.question)
    except ValueError as validation_error:
        logger.warning("Validation error: %s", validation_error)
        raise HTTPException(status_code=400, detail=str(validation_error))

    if not app.state.rag_pipeline:
        logger.error("Vector database is not available during /ask request")
        raise HTTPException(
            status_code=500,
            detail="RAG pipeline is unavailable. Build the vector database with backend/ingest.py before asking questions.",
        )

    try:
        retrieval_count = request.retrieval_count if request.retrieval_count else None
        response = app.state.rag_pipeline.ask(request.question.strip(), retrieval_count=retrieval_count)
        return response
    except Exception as error:
        logger.exception("Error processing question: %s", error)
        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the answer. Please try again later.",
        )
