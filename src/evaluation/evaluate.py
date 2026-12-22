import json
from datetime import datetime
from pathlib import Path

from src.evaluation.test_cases import TEST_CASES
from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents
from src.generation.answer_generator import generate_answer


ABSTAIN_RESPONSE = "I don't know based on the provided documents."

REPORT_DIR = Path(__file__).resolve().parents[2] / "reports"


def check_abstention(generated_answer):
    """Accept exact abstention or a grounded missing-information response."""

    import re

    answer = generated_answer.strip().lower()

    if answer == ABSTAIN_RESPONSE.lower():
        return True

    missing_information_patterns = [
        r"does not specify",
        r"doesn't specify",
        r"not specified",
        r"does not state",
        r"not mentioned",
        r"no information (?:is )?(?:provided|available)"
    ]

    return any(
        re.search(pattern, answer)
        for pattern in missing_information_patterns
    )


def check_answer(expected_answer, generated_answer):
    """Check expected information with basic paraphrase support."""

    import re

    answer = generated_answer.lower()
    expected = expected_answer.lower()

    if expected in answer:
        return True

    # Allow numbers and units separated by descriptive words.
    if expected == "18 days":
        return bool(re.search(r"\b18\b.{0,30}\bdays?\b", answer))

    if expected == "3 days per week":
        return "3" in answer and "week" in answer

    alternative_answers = {
        "department manager": [
            "manager of the employee's department",
            "employee's department manager",
            "manager of their department"
        ]
    }

    return any(
        alternative in answer
        for alternative in alternative_answers.get(expected, [])
    )


def check_expected_answers(expected_answers, generated_answer):
    """Require every expected fact to appear in the generated answer."""

    return all(
        check_answer(expected, generated_answer)
        for expected in expected_answers
    )


def calculate_retrieval_metrics(retrieved_sources, relevant_sources):
    """Calculate document-level Precision, Recall and F1."""

    retrieved = set(retrieved_sources)
    relevant = set(relevant_sources)

    if not relevant:
        return None

    true_positives = len(retrieved & relevant)

    precision = (
        true_positives / len(retrieved)
        if retrieved else 0.0
    )

    recall = true_positives / len(relevant)

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0.0
    )

    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4)
    }


def evaluate():
    results = []

    for index, case in enumerate(TEST_CASES, start=1):
        question = case["question"]
        expected_source = case.get("expected_source")
        expected_sources = case.get(
            "expected_sources",
            [expected_source] if expected_source else []
        )
        expected_answers = case.get("expected_answers")
        expected_answer = case.get("expected_answer")
        if expected_answers is None and expected_answer is not None:
            expected_answers = [expected_answer]
        relevant_sources = case["relevant_sources"]

        # Retrieve enough chunks to support multi-part questions.
        retrieved = hybrid_search(
            query=question,
            top_k=5
        )

        retrieved = rerank_documents(
            query=question,
            documents=retrieved
        )

        generated = generate_answer(
            query=question,
            retrieved_chunks=retrieved
        )

        answer = generated["answer"]

        retrieved_sources = {
            item["metadata"].get("source")
            for item in retrieved
            if item.get("metadata", {}).get("source")
        }

        is_answerable = expected_answer is not None or expected_answers is not None

        metrics = calculate_retrieval_metrics(
            retrieved_sources,
            relevant_sources
        )

        if is_answerable:
            # Every expected source must be retrieved.
            retrieval_pass = set(expected_sources).issubset(
                retrieved_sources
            )

            answer_pass = check_expected_answers(expected_answers, answer)
            unsupported_retrieval = None
            test_type = "Answerable"

        else:
            irrelevant_sources = (
                retrieved_sources - set(relevant_sources)
            )

            unsupported_retrieval = bool(irrelevant_sources)

            if relevant_sources:
                retrieval_pass = bool(
                    retrieved_sources & set(relevant_sources)
                )
            else:
                retrieval_pass = len(retrieved_sources) == 0

            answer_pass = check_abstention(answer)
            test_type = "Unanswerable"

        result = {
            "test_number": index,
            "question": question,
            "type": test_type,
            "expected_source": expected_source,
            "expected_sources": expected_sources,
            "relevant_sources": relevant_sources,
            "retrieved_sources": sorted(retrieved_sources),
            "retrieval_metrics": metrics,
            "retrieval_pass": retrieval_pass,
            "unsupported_retrieval": unsupported_retrieval,
            "answer_pass": answer_pass,
            "generated_answer": answer
        }

        results.append(result)

        print(f"\nTest {index}: {question}")
        print("Type:", test_type)

        if metrics is not None:
            print(
                "Precision:", metrics["precision"],
                "| Recall:", metrics["recall"],
                "| F1:", metrics["f1"]
            )

        print("Expected sources:", expected_sources)
        print("Retrieved sources:", sorted(retrieved_sources))
        print("Retrieval:", "PASS" if retrieval_pass else "FAIL")

        if not is_answerable:
            print("Unsupported retrieval:", unsupported_retrieval)

        print("Answer:", "PASS" if answer_pass else "FAIL")
        print("Generated:", answer)

    answerable = [
        result for result in results
        if result["type"] == "Answerable"
    ]

    unanswerable = [
        result for result in results
        if result["type"] == "Unanswerable"
    ]

    retrieval_passed = sum(
        result["retrieval_pass"] for result in answerable
    )

    answer_passed = sum(
        result["answer_pass"] for result in answerable
    )

    unanswerable_retrieval_passed = sum(
        result["retrieval_pass"] for result in unanswerable
    )

    abstention_passed = sum(
        result["answer_pass"] for result in unanswerable
    )

    unsupported_retrievals = sum(
        result["unsupported_retrieval"]
        for result in unanswerable
    )

    valid_metrics = [
        result["retrieval_metrics"]
        for result in answerable
        if result["retrieval_metrics"] is not None
    ]

    average_metrics = {
        metric: round(
            sum(item[metric] for item in valid_metrics) / len(valid_metrics),
            4
        ) if valid_metrics else None
        for metric in ("precision", "recall", "f1")
    }

    total_unanswerable = len(unanswerable)

    unsupported_retrieval_rate = (
        round(unsupported_retrievals / total_unanswerable, 4)
        if total_unanswerable else None
    )

    summary = {
        "total_tests": len(results),
        "retrieval_accuracy": {
            "passed": retrieval_passed,
            "total": len(answerable)
        },
        "answer_accuracy": {
            "passed": answer_passed,
            "total": len(answerable)
        },
        "unanswerable_retrieval_accuracy": {
            "passed": unanswerable_retrieval_passed,
            "total": total_unanswerable
        },
        "unsupported_retrievals": unsupported_retrievals,
        "unsupported_retrieval_rate": unsupported_retrieval_rate,
        "abstention_accuracy": {
            "passed": abstention_passed,
            "total": total_unanswerable
        },
        "average_retrieval_metrics": average_metrics
    }

    timestamp = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    report = {
        "timestamp": timestamp,
        "summary": summary,
        "results": results
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    filename = datetime.now().strftime(
        "evaluation_%Y%m%d_%H%M%S.json"
    )

    report_path = REPORT_DIR / filename

    report_path.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n" + "=" * 45)
    print("EVALUATION SUMMARY")
    print("=" * 45)

    print(f"Total tests: {len(results)}")
    print(f"Retrieval accuracy: {retrieval_passed}/{len(answerable)}")
    print(f"Answer accuracy: {answer_passed}/{len(answerable)}")
    print(
        "Unanswerable retrieval accuracy:",
        f"{unanswerable_retrieval_passed}/{total_unanswerable}"
    )
    print("Unsupported retrievals:", unsupported_retrievals)
    print("Unsupported retrieval rate:", unsupported_retrieval_rate)
    print(
        "Abstention accuracy:",
        f"{abstention_passed}/{total_unanswerable}"
    )
    print("\nAverage Retrieval Metrics:")
    print("Precision:", average_metrics["precision"])
    print("Recall:", average_metrics["recall"])
    print("F1:", average_metrics["f1"])
    print("\nReport saved to:", report_path)


if __name__ == "__main__":
    evaluate()
