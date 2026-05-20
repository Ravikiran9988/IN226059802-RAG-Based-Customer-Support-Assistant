from __future__ import annotations

from pathlib import Path
from typing import List

from langchain.document_loaders import PyPDFLoader
from langchain.embeddings import SentenceTransformerEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS

from .config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, VECTOR_DB_DIR, VECTOR_STORE_PATH
from .logger import get_logger

logger = get_logger(__name__)


def get_embedding_model() -> SentenceTransformerEmbeddings:
    return SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")


def build_vector_store() -> FAISS:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    pdf_paths: List[Path] = sorted(DATA_DIR.glob("*.pdf"))
    if not pdf_paths:
        raise FileNotFoundError("No PDF files found in the data folder. Add PDF documents to the /data directory.")

    logger.info("Starting ingestion for %s PDF(s)", len(pdf_paths))

    docs = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

    for pdf_path in pdf_paths:
        logger.info("Loading PDF: %s", pdf_path.name)
        file_loader = PyPDFLoader(str(pdf_path))
        file_docs = file_loader.load()
        for document in file_docs:
            document.metadata["source"] = pdf_path.name
            chunks = splitter.split_documents([document])
            docs.extend(chunks)

    if not docs:
        raise ValueError("No text extracted from PDF files during ingestion.")

    embeddings = get_embedding_model()
    vector_store = FAISS.from_documents(docs, embeddings)
    vector_store.save_local(str(VECTOR_STORE_PATH))

    logger.info("Saved vector store to %s", VECTOR_STORE_PATH)
    return vector_store


def load_vector_store() -> FAISS:
    embeddings = get_embedding_model()
    if not VECTOR_STORE_PATH.exists():
        raise FileNotFoundError("Saved FAISS vector database not found. Run backend/ingest.py to build it.")

    vector_store = FAISS.load_local(str(VECTOR_STORE_PATH), embeddings)
    logger.info("Loaded vector store from %s", VECTOR_STORE_PATH)
    return vector_store
