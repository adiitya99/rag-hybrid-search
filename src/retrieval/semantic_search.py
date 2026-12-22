from src.retrieval.vector_store import collection, generate_embeddings


def semantic_search(
    query: str,
    top_k: int = 5,
    where: dict | None = None,
    max_distance: float | None = None
) -> list[dict]:
    """
    Retrieve relevant document chunks using vector similarity.

    Lower cosine distance indicates a closer match.
    max_distance optionally filters weak matches.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if max_distance is not None and not 0 <= max_distance <= 2:
        raise ValueError("max_distance must be between 0 and 2.")

    if collection.count() == 0:
        return []

    query_embedding = generate_embeddings([query])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    for i in range(len(results["ids"][0])):
        distance = results["distances"][0][i]

        if max_distance is not None and distance > max_distance:
            continue

        matches.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": distance
        })

    return matches
