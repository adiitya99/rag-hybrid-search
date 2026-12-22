from pathlib import Path

import ollama
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from src.ingestion.ingestion_pipeline import ingest_document
from src.generation.answer_generator import generate_answer
from src.retrieval.vector_store import collection


app = FastAPI(
    title="Hybrid RAG API",
    description="API for document ingestion and hybrid retrieval over internal documents.",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
SUPPORTED_FORMATS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 20 * 1024 * 1024


@app.get("/")
def root():
    return {
        "message": "Hybrid RAG API is running",
        "status": "online"
    }


@app.get("/health")
def health_check():
    components = {
        "chroma_db": "healthy",
        "ollama": "healthy"
    }

    try:
        document_count = collection.count()
    except Exception as error:
        components["chroma_db"] = f"unavailable: {error}"
        document_count = None

    try:
        ollama.list()
    except Exception as error:
        components["ollama"] = f"unavailable: {error}"

    overall_status = (
        "healthy"
        if all(value == "healthy" for value in components.values())
        else "degraded"
    )

    return {
        "status": overall_status,
        "components": components,
        "indexed_chunks": document_count
    }


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    filename = Path(file.filename).name
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    destination = RAW_DIR / filename

    if destination.exists():
        raise HTTPException(
            status_code=409,
            detail="A file with this name already exists."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 20 MB."
        )

    try:
        destination.write_bytes(content)

        result = ingest_document(str(destination))

        return {
            "message": "Document uploaded and indexed successfully.",
            **result
        }

    except Exception as error:
        if destination.exists():
            destination.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document ingestion failed: {error}"
        )

    finally:
        await file.close()


@app.get("/documents")
def list_documents():
    stored = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in stored["metadatas"] or []:
        source = metadata.get("source", "unknown")

        if source not in documents:
            documents[source] = {
                "filename": source,
                "file_type": metadata.get("file_type"),
                "chunks": 0
            }

        documents[source]["chunks"] += 1

    return {
        "total_documents": len(documents),
        "total_chunks": len(stored["ids"]),
        "documents": sorted(
            documents.values(),
            key=lambda item: item["filename"]
        )
    }


@app.delete("/documents/{filename}")
def remove_document(filename: str):
    # Prevent directory traversal.
    if Path(filename).name != filename or filename in {".", ".."}:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    file_path = RAW_DIR / filename

    try:
        from src.retrieval.vector_store import delete_document

        deleted_chunks = delete_document(filename)

        if deleted_chunks == 0 and not file_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        if file_path.is_file():
            file_path.unlink()

        return {
            "message": "Document deleted successfully.",
            "filename": filename,
            "chunks_deleted": deleted_chunks
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document deletion failed: {error}"
        )

from pydantic import BaseModel, Field
from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)
    source: str | None = None


@app.post("/search")
def search_documents(request: SearchRequest):
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty."
        )

    where = (
        {"source": request.source}
        if request.source
        else None
    )

    try:
        results = hybrid_search(
            query=request.query,
            top_k=request.top_k,
            where=where
        )

        results = rerank_documents(
            query=request.query,
            documents=results
        )

        generated = generate_answer(
            query=request.query,
            retrieved_chunks=results
        )

        return {
            "query": request.query,
            "answer": generated["answer"],
            "sources": generated["sources"],
            "total_results": len(results),
            "results": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {error}"
        )

@app.post("/ask")
def ask_question(request: SearchRequest):
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    where = (
        {"source": request.source}
        if request.source
        else None
    )

    try:
        results = hybrid_search(
            query=request.query,
            top_k=request.top_k,
            where=where
        )

        results = rerank_documents(
            query=request.query,
            documents=results
        )

        generated = generate_answer(
            query=request.query,
            retrieved_chunks=results
        )

        return {
            "question": request.query,
            "answer": generated["answer"],
            "sources": generated["sources"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {error}"
        )
