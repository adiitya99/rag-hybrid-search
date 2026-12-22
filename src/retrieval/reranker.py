import re
from src.retrieval.bm25_search import tokenize


STOP_WORDS = {
    "how", "what", "which", "who", "when", "where",
    "is", "are", "was", "were", "the", "a", "an",
    "of", "for", "to", "in", "on", "and", "or",
    "must", "can", "do", "does", "be", "by",
    "employees", "employee", "required", "apply",
    "company", "policy"
}

SYNONYMS = {
    "backed": "backup",
    "passwords": "password",
    "characters": "character",
    "backups": "backup",
    "laptops": "laptop",
    "computers": "computer",
    "protected": "protect",
    "encryption": "encrypt",
    "encrypted": "encrypt",
    "installing": "install",
    "installed": "install",
    "downloads": "download",
    "restrictions": "restriction",
    "remotely": "remote",
    "weekly": "week",
    "working": "work"
}


def normalize_tokens(text: str) -> set[str]:
    """Normalize words and remove common question words."""

    text = text.lower()
    text = re.sub(r"\bbacked\s+up\b", "backup", text)
    text = re.sub(r"\bworking\s+from\s+home\b", "work remotely", text)
    text = re.sub(r"\bsecurity\s+measures\b", "protect", text)

    return {
        SYNONYMS.get(token, token)
        for token in tokenize(text)
        if token not in STOP_WORDS
    }


def split_query(query: str) -> list[str]:
    """Split a multi-part question into independent clauses."""

    clauses = re.split(
        r"\s+(?:and|or)\s+",
        query,
        flags=re.IGNORECASE
    )

    return [clause.strip() for clause in clauses if clause.strip()]



def has_required_evidence(query: str, document: str) -> bool:
    """Reject documents missing the specific subject requested."""

    query_lower = query.lower()
    document_lower = document.lower()

    # Distinguish leave categories.
    if re.search(r"\bmaternity\s+leave\b", query_lower):
        if not re.search(r"\bmaternity\s+leave\b", document_lower):
            return False

    if re.search(r"\bcasual\s+leave\b", query_lower):
        if not re.search(r"\bcasual\s+leave\b", document_lower):
            return False

    # A remote-work policy mentioning meetings does not identify
    # which software or platform employees should use.
    if (
        re.search(r"\bsoftware\b", query_lower)
        and re.search(r"\bremote\s+meetings?\b", query_lower)
    ):
        software_evidence = re.search(
            r"\b(software|platform|application|app|tool)\b",
            document_lower
        )
        meeting_evidence = re.search(
            r"\b(meeting|meetings)\b",
            document_lower
        )

        if not (software_evidence and meeting_evidence):
            return False

    return True


def calculate_relevance(query: str, document: str) -> dict:
    """Score document relevance independently for each query clause."""

    document_tokens = normalize_tokens(document)
    clauses = split_query(query)

    matched_clauses = []
    total_score = 0.0

    for clause in clauses:
        clause_tokens = normalize_tokens(clause)

        if not clause_tokens:
            continue

        matched = clause_tokens.intersection(document_tokens)

        score = len(matched) / len(clause_tokens)

        if score >= 0.40:
            matched_clauses.append(clause)
            total_score += score

    relevant = bool(matched_clauses)

    return {
        "relevant": relevant,
        "score": round(total_score, 4),
        "reason": (
            f"Matched {len(matched_clauses)} of "
            f"{len(clauses)} question clauses."
        )
    }



def is_document_summary_query(query: str) -> bool:
    """Identify broad questions asking for document topics or contents."""

    summary_patterns = [
        r"what topics? .*covered",
        r"what .*covered in .*document",
        r"what .*discussed in .*document",
        r"summarize .*document",
        r"give .*overview .*document",
        r"what does .*document contain"
    ]

    return any(
        re.search(pattern, query.lower())
        for pattern in summary_patterns
    )


def rerank_documents(query: str, documents: list[dict]) -> list[dict]:
    """Filter documents using clause-level relevance scoring."""

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if not documents:
        return []

    # Preserve retrieved chunks for broad document-summary questions.
    if is_document_summary_query(query):
        return sorted(
            documents,
            key=lambda item: item.get("semantic_rank", float("inf"))
        )

    relevant_documents = []

    for document in documents:
        if not has_required_evidence(query, document["text"]):
            continue

        decision = calculate_relevance(
            query,
            document["text"]
        )

        document["reranker_score"] = decision["score"]
        document["reranker_reason"] = decision["reason"]

        if decision["relevant"]:
            relevant_documents.append(document)

    return sorted(
        relevant_documents,
        key=lambda item: item["reranker_score"],
        reverse=True
    )
