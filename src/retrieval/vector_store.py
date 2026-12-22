import hashlib
import ollama
import chromadb


EMBEDDING_MODEL = "nomic-embed-text"
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "internal_documents"


client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate local embeddings using Ollama."""

    if not texts:
        return []

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=texts
    )

    return response.embeddings


def generate_chunk_id(chunk: dict) -> str:
    """Generate a deterministic ID for a document chunk."""

    source = chunk["metadata"].get("source", "unknown")
    chunk_id = chunk["metadata"].get("chunk_id", 0)
    text = chunk["text"]

    unique_content = f"{source}|{chunk_id}|{text}"

    return hashlib.sha256(
        unique_content.encode("utf-8")
    ).hexdigest()


def store_chunks(chunks: list[dict]) -> int:
    """Store chunks and remove obsolete chunks for the same source."""

    if not chunks:
        return 0

    sources = {
        chunk["metadata"].get("source", "unknown")
        for chunk in chunks
    }

    if len(sources) != 1:
        raise ValueError(
            "store_chunks expects chunks from exactly one source."
        )

    source = next(iter(sources))

    ids = [generate_chunk_id(chunk) for chunk in chunks]
    texts = [chunk["text"] for chunk in chunks]
    embeddings = generate_embeddings(texts)

    metadatas = [
        {
            key: value
            for key, value in chunk["metadata"].items()
            if value is not None
        }
        for chunk in chunks
    ]

    # Insert or update the current document chunks.
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # Find old chunks belonging to this document.
    existing = collection.get(
        where={"source": source},
        include=["metadatas"]
    )

    current_ids = set(ids)

    obsolete_ids = [
        existing_id
        for existing_id in existing["ids"]
        if existing_id not in current_ids
    ]

    # Remove obsolete chunks and legacy duplicates.
    if obsolete_ids:
        collection.delete(ids=obsolete_ids)

    return len(ids)


def delete_document(source: str) -> int:
    """Delete all chunks belonging to a document source."""

    if not source.strip():
        raise ValueError("Source filename cannot be empty")

    existing = collection.get(
        where={"source": source},
        include=["metadatas"]
    )

    ids = existing["ids"]

    if ids:
        collection.delete(ids=ids)

    return len(ids)


def get_collection_count() -> int:
    """Return the total number of stored chunks."""

    return collection.count()
