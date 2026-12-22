import time
from statistics import mean

from src.evaluation.test_cases import TEST_CASES
from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents
from src.generation.answer_generator import generate_answer


retrieval_times = []
reranking_times = []
generation_times = []
total_times = []

print("Starting latency benchmark...")

for index, case in enumerate(TEST_CASES, start=1):
    query = case["question"]

    total_start = time.perf_counter()

    start = time.perf_counter()
    retrieved = hybrid_search(query, top_k=1)
    retrieval_time = time.perf_counter() - start

    start = time.perf_counter()
    reranked = rerank_documents(query, retrieved)
    reranking_time = time.perf_counter() - start

    start = time.perf_counter()
    generate_answer(query, reranked)
    generation_time = time.perf_counter() - start

    total_time = time.perf_counter() - total_start

    retrieval_times.append(retrieval_time)
    reranking_times.append(reranking_time)
    generation_times.append(generation_time)
    total_times.append(total_time)

    print(f"\nTest {index}: {query}")
    print(f"Retrieval:   {retrieval_time:.3f} seconds")
    print(f"Reranking:   {reranking_time:.3f} seconds")
    print(f"Generation:  {generation_time:.3f} seconds")
    print(f"Total:       {total_time:.3f} seconds")


print("\n" + "=" * 45)
print("AVERAGE LATENCY")
print("=" * 45)

print(f"Retrieval:  {mean(retrieval_times):.3f} seconds")
print(f"Reranking:  {mean(reranking_times):.3f} seconds")
print(f"Generation: {mean(generation_times):.3f} seconds")
print(f"Total:      {mean(total_times):.3f} seconds")
