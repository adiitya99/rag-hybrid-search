from src.retrieval.semantic_search import semantic_search
from src.retrieval.bm25_search import bm25_search


DEFAULT_MAX_DISTANCE = 0.45


def hybrid_search(
    query: str,
    top_k: int = 5,
    semantic_weight: float = 1.0,
    keyword_weight: float = 1.0,
    rrf_k: int = 60,
    where: dict | None = None,
    max_distance: float | None = DEFAULT_MAX_DISTANCE
) -> list[dict]:
    """Combine semantic and BM25 results using Reciprocal Rank Fusion."""

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    if rrf_k <= 0:
        raise ValueError("rrf_k must be greater than zero")

    if semantic_weight < 0 or keyword_weight < 0:
        raise ValueError("Search weights cannot be negative")

    if semantic_weight == 0 and keyword_weight == 0:
        raise ValueError("At least one search weight must be positive")

    search_query = query.lower().replace(
        "working from home",
        "working remotely"
    )

    semantic_results = semantic_search(
        search_query,
        top_k=top_k,
        where=where,
        max_distance=max_distance
    )

    # Reject the query if semantic retrieval finds no sufficiently
    # relevant context. Do not allow BM25 alone to bypass this gate.
    if not semantic_results:
        return []

    keyword_results = bm25_search(
        search_query,
        top_k=top_k,
        where=where
    )

    fused_results = {}

    def add_results(results, weight, rank_field):
        for rank, result in enumerate(results, start=1):
            metadata = result.get("metadata") or {}

            key = (
                metadata.get("source"),
                metadata.get("chunk_id"),
                result["text"]
            )

            if key not in fused_results:
                fused_results[key] = {
                    "text": result["text"],
                    "metadata": metadata,
                    "rrf_score": 0.0,
                    "semantic_rank": None,
                    "keyword_rank": None
                }

            fused_results[key]["rrf_score"] += (
                weight / (rrf_k + rank)
            )

            fused_results[key][rank_field] = rank

    add_results(
        semantic_results,
        semantic_weight,
        "semantic_rank"
    )

    # Only fuse keyword results that also passed semantic filtering.
    semantic_keys = {
        (
            result["metadata"].get("source"),
            result["metadata"].get("chunk_id"),
            result["text"]
        )
        for result in semantic_results
    }

    filtered_keyword_results = [
        result
        for result in keyword_results
        if (
            result["metadata"].get("source"),
            result["metadata"].get("chunk_id"),
            result["text"]
        ) in semantic_keys
    ]

    add_results(
        filtered_keyword_results,
        keyword_weight,
        "keyword_rank"
    )

    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    return ranked_results[:top_k]
