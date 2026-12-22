import re
from rank_bm25 import BM25Okapi
from src.retrieval.vector_store import collection


def tokenize(text: str) -> list[str]:
    """Convert text into lowercase word tokens."""
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


def bm25_search(
    query: str,
    top_k: int = 5,
    where: dict | None = None
) -> list[dict]:
    """Search document chunks using BM25 with optional metadata filtering."""

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    stored = collection.get(
        where=where,
        include=["documents", "metadatas"]
    )

    documents = stored["documents"] or []
    metadatas = stored["metadatas"] or []

    if not documents:
        return []

    tokenized_documents = [tokenize(doc) for doc in documents]

    bm25 = BM25Okapi(tokenized_documents)
    scores = bm25.get_scores(query_tokens)

    matching_indices = [
        i for i, tokens in enumerate(tokenized_documents)
        if set(query_tokens).intersection(tokens)
    ]

    ranked_indices = sorted(
        matching_indices,
        key=lambda i: scores[i],
        reverse=True
    )

    return [
        {
            "text": documents[index],
            "metadata": metadatas[index],
            "score": float(scores[index])
        }
        for index in ranked_indices[:top_k]
    ]
