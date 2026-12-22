from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents

questions = [
    "How many casual leave days do employees receive?",
    "How many unused annual leave days can employees carry forward?",
    "Who approves leave requests?"
]

for question in questions:
    print("\n" + "=" * 70)
    print("QUESTION:", question)

    retrieved = hybrid_search(question, top_k=2)
    print("Before reranking:", len(retrieved))

    reranked = rerank_documents(question, retrieved)
    print("After reranking:", len(reranked))

    for result in reranked:
        print("Source:", result["metadata"]["source"])
        print("Reason:", result.get("reranker_reason"))
        print("Text:", result["text"])
