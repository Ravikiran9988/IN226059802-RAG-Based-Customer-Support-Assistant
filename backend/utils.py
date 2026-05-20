from __future__ import annotations

from typing import List

from langchain.schema import Document


def validate_question(question: str) -> None:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty. Please provide a valid query.")


def build_prompt(question: str, docs: List[Document]) -> str:
    context_parts = []
    for index, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown source")
        snippet = doc.page_content.strip()
        context_parts.append(f"[{index}] Source: {source}\n{snippet}")

    context = "\n\n".join(context_parts)
    return (
        "You are a customer support assistant. Answer the question using only the context provided below."
        " Provide concise, factual responses and cite the source numbers at the end."
        " If the answer is not found in the documents, respond that you do not have enough information.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
    )


def format_sources(docs: List[Document]) -> List[str]:
    sources = []
    for index, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown source")
        if source not in sources:
            sources.append(f"[{index}] {source}")
    return sources
