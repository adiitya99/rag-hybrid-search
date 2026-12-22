# Hybrid RAG Assistant

A local Retrieval-Augmented Generation (RAG) application that allows users to upload documents, retrieve relevant information using hybrid search, and generate answers grounded in document content.

## Features

- PDF, DOCX, and TXT document ingestion
- Document text extraction and chunking
- Semantic search using ChromaDB
- Keyword retrieval using BM25
- Hybrid retrieval using Reciprocal Rank Fusion (RRF)
- Custom relevance reranking and evidence filtering
- Local answer generation using Ollama
- Evidence-based abstention
- FastAPI backend and Streamlit frontend
- Document upload and deletion
- Retrieval and answer evaluation framework

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Ranking | Reciprocal Rank Fusion |
| LLM Runtime | Ollama |
| PDF Processing | PyMuPDF |
| DOCX Processing | python-docx |

## Architecture

```text

User
  |
  v
Streamlit Frontend
  |
  v
FastAPI Backend
  |
  v
Hybrid Retrieval
  |
  +--> Semantic Search (ChromaDB)
  |
  +--> Keyword Search (BM25)
  |
  v
Reciprocal Rank Fusion
  |
  v
Reranking and Evidence Filtering
  |
  v
Ollama Answer Generation
  |
  v
Final Answer



```

## Prerequisites

- Python 3.10+
- Git
- Ollama

## Model Setup

- Chat model: `qwen2.5:3b`
- Embedding model: `nomic-embed-text`

Download the required models:

    ollama pull qwen2.5:3b
    ollama pull nomic-embed-text

Make sure Ollama is running before starting the application.

## Installation

Clone the repository using Git:

    git clone YOUR_GITHUB_REPOSITORY_URL
    cd rag-hybrid-search

Create and activate a virtual environment:

    python -m venv venv
    .\venv\Scripts\Activate.ps1

Install dependencies using:

    pip install -r requirements.txt

## Running the Application

Start the FastAPI backend:

    uvicorn api.main:app --reload

Start the Streamlit frontend in a separate terminal:

    streamlit run frontend/app.py

Open the application in your browser at:

    http://localhost:8501

API documentation:

    http://127.0.0.1:8000/docs

## Evaluation

Run the evaluation suite from the project root:

    python -m src.evaluation.evaluate

The evaluation checks:

- Retrieval precision, recall, and F1 score
- Answer correctness for answerable questions
- Retrieval behavior for unanswerable questions
- Evidence-based abstention when sufficient information is unavailable

Evaluation results are saved in the `reports/` directory.

## Limitations

- Answer quality depends on the content and quality of uploaded documents.
- Retrieval relevance may vary with query wording.
- The application runs locally and requires Ollama.
- Evaluation metrics reflect the current test dataset and do not guarantee performance on unseen documents or questions.

## Future Improvements

- Improve retrieval for paraphrased queries.
- Expand evaluation with more diverse test cases.
- Add support for additional document formats.
- Improve reranking and evidence validation.
