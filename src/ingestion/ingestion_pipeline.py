from pathlib import Path

from src.ingestion.document_loader import load_document
from src.ingestion.text_splitter import split_documents
from src.retrieval.vector_store import store_chunks


SUPPORTED_FORMATS = {".pdf", ".docx", ".txt"}


def ingest_document(
    file_path: str,
    chunk_size: int = 800,
    chunk_overlap: int = 150
) -> dict:
    """Load, split, and store a single document."""

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {path}")

    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported file format: {path.suffix}")

    documents = load_document(str(path))

    chunks = split_documents(
        documents,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    if not chunks:
        raise ValueError("No chunks were generated.")

    stored_count = store_chunks(chunks)

    return {
        "filename": path.name,
        "documents_extracted": len(documents),
        "chunks_created": len(chunks),
        "chunks_stored": stored_count
    }


def ingest_directory(
    directory_path: str,
    chunk_size: int = 800,
    chunk_overlap: int = 150
) -> dict:
    """Ingest all supported documents from a directory."""

    directory = Path(directory_path)

    if not directory.exists() or not directory.is_dir():
        raise NotADirectoryError(f"Invalid directory: {directory}")

    files = sorted(
        file for file in directory.iterdir()
        if file.is_file() and file.suffix.lower() in SUPPORTED_FORMATS
    )

    results = []
    errors = []

    for file in files:
        try:
            result = ingest_document(
                str(file),
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            results.append(result)

        except Exception as error:
            errors.append({
                "filename": file.name,
                "error": str(error)
            })

    return {
        "directory": str(directory),
        "files_found": len(files),
        "files_processed": len(results),
        "files_failed": len(errors),
        "total_chunks_created": sum(
            item["chunks_created"] for item in results
        ),
        "total_chunks_stored": sum(
            item["chunks_stored"] for item in results
        ),
        "results": results,
        "errors": errors
    }
