# RAG Support Assistant

A production-style Retrieval-Augmented Generation (RAG) customer support assistant built using Python, FastAPI, LangChain, FAISS, Streamlit, and Groq API.

## Project Overview

This repository provides a clean modular architecture for building a customer-facing knowledge assistant. It ingests PDF documents, stores embeddings in FAISS, retrieves relevant context using LangChain, and generates answers using Groq's LLM.

## Project Structure

```text
rag-support-assistant/
│
├── backend/
│   ├── config.py
│   ├── ingest.py
│   ├── logger.py
│   ├── main.py
│   ├── rag_pipeline.py
│   ├── vector_store.py
│   ├── utils.py
│   └── __init__.py
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
├── vector_db/
├── logs/
├── requirements.txt
├── .env
├── .env.example
└── README.md
```

## Key Features

- Multi-PDF knowledge ingestion
- Document text extraction with `PyPDFLoader`
- Chunking using `RecursiveCharacterTextSplitter`
- Embeddings generated with `sentence-transformers`
- FAISS vector store saved locally
- Retrieval-augmented query pipeline using LangChain
- Groq LLM integration for answer generation
- FastAPI backend with `/ask` endpoint
- Streamlit frontend for conversational UI
- Central logging in `logs/app.log`
- Error handling for missing inputs, missing DB, and ingestion failures

## Requirements

- Python 3.11+
- `fastapi`
- `uvicorn`
- `langchain`
- `langchain-groq`
- `sentence-transformers`
- `faiss-cpu`
- `streamlit`
- `python-dotenv`
- `pypdf`
- `requests`

## Setup Instructions

1. Open a terminal at the project root.
2. Create and activate a Python virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

3. Install dependencies.

```powershell
pip install -r requirements.txt
```

4. Copy the environment example and update values.

```powershell
copy .env.example .env
```

5. Edit `.env` and add your Groq API key.

```text
GROQ_API_KEY=YOUR_GROQ_API_KEY_HERE
BACKEND_URL=http://127.0.0.1:8000
```

6. Add one or more PDF files to the `data/` folder.

## Ingest Documents

Build the FAISS vector database from the PDF documents.

```powershell
python backend/ingest.py
```

Ingestion will:

- Load all PDFs from `data/`
- Extract text pages with `PyPDFLoader`
- Split text into chunks of 500 characters with 50-character overlap
- Generate sentence embeddings
- Save the FAISS index to `vector_db/`

## Run the Backend

Start the FastAPI service.

```powershell
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000` to verify the service.

## Run the Frontend

Start the Streamlit UI.

```powershell
streamlit run frontend/streamlit_app.py
```

The Streamlit app provides:

- A question input box
- A submit button
- Loading spinner
- Answer display
- Source citations
- Error handling

## API Usage

### Health check

```http
GET /
```

Example response:

```json
{
  "message": "RAG Assistant Running"
}
```

### Ask a question

```http
POST /ask
Content-Type: application/json
```

Request body:

```json
{
  "question": "What is the refund policy?",
  "retrieval_count": 4
}
```

Response example:

```json
{
  "answer": "The refund policy states ...",
  "sources": ["[1] customer_support_guide.pdf", "[2] terms.pdf"]
}
```

## Architecture Details

- `backend/config.py`: environment loading and constants
- `backend/logger.py`: Rotating file logging configuration
- `backend/vector_store.py`: PDF ingestion, chunking, embeddings, and FAISS persistence
- `backend/rag_pipeline.py`: retrieval logic, prompt building, and Groq LLM calls
- `backend/main.py`: FastAPI app, health check, and `/ask` endpoint
- `backend/ingest.py`: command-line ingestion entrypoint
- `backend/utils.py`: validation, prompt construction, and source formatting
- `frontend/streamlit_app.py`: Streamlit interface and API integration

## RAG Workflow

1. Ingest PDFs into the vector database.
2. Convert user questions into queries.
3. Retrieve the most relevant chunks from FAISS.
4. Build a prompt with document context.
5. Send the prompt to Groq LLM.
6. Return the generated answer and source citations.

## Groq API Setup

1. Obtain a Groq API key.
2. Paste it into `.env` under `GROQ_API_KEY`.
3. The backend automatically loads it using `python-dotenv`.
4. The project uses the `llama3-70b-8192` model at temperature `0`.

## Notes

- The project does not use Docker or Kubernetes.
- Logs are written to `logs/app.log`.
- `data/` stores PDF sources.
- `vector_db/` stores the saved FAISS index.

## Useful Commands

- Install dependencies: `pip install -r requirements.txt`
- Build vector DB: `python backend/ingest.py`
- Run backend: `uvicorn backend.main:app --reload`
- Run frontend: `streamlit run frontend/streamlit_app.py`
