from __future__ import annotations

import os
from typing import List

from langchain.schema import Document
from langchain_groq import Groq

from .config import DEFAULT_RETRIEVAL_COUNT, GROQ_MODEL, TEMPERATURE, GROQ_API_KEY
from .logger import get_logger
from .utils import build_prompt, format_sources
from .vector_store import FAISS

logger = get_logger(__name__)


class RAGPipeline:
    def __init__(self, vector_store: FAISS, retrieval_count: int = DEFAULT_RETRIEVAL_COUNT) -> None:
        if not GROQ_API_KEY:
            raise EnvironmentError("GROQ_API_KEY is missing. Add it to .env before starting the service.")
        self.vector_store = vector_store
        self.retrieval_count = retrieval_count
        self.llm = self._build_llm()

    def _build_llm(self) -> Groq:
        os.environ["GROQ_API_KEY"] = GROQ_API_KEY
        return Groq(model=GROQ_MODEL, temperature=TEMPERATURE)

    def ask(self, question: str, retrieval_count: int | None = None) -> dict:
        logger.info("Received query: %s", question)
        k = retrieval_count if retrieval_count and retrieval_count > 0 else self.retrieval_count
        docs: List[Document] = self.vector_store.similarity_search(question, k=k)

        if not docs:
            return {"answer": "No relevant documents were found for this question.", "sources": []}

        prompt = build_prompt(question, docs)
        logger.info("Sending prompt to Groq LLM")

        raw_response = self.llm(prompt)
        answer_text = self._extract_text(raw_response)
        sources = format_sources(docs)

        return {"answer": answer_text.strip(), "sources": sources}

    @staticmethod
    def _extract_text(response: object) -> str:
        if isinstance(response, str):
            return response
        if hasattr(response, "generations"):
            generations = getattr(response, "generations")
            if generations and generations[0]:
                candidate = generations[0][0]
                return getattr(candidate, "text", str(candidate))
        if hasattr(response, "text"):
            return getattr(response, "text")
        return str(response)
