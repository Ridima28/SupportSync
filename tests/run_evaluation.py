import json
import time
from pathlib import Path

from deepeval.test_case import LLMTestCase

from .app_adapter import run_supportsync
from .metrics import ALL_METRICS

from .retrieval_metrics import calculate_retrieval_metrics


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset.json"

RESULTS_DIR = BASE_DIR / "results"

RESULTS_DIR.mkdir(exist_ok=True)


def load_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_question(item):

    question = item["question"]

    print(f"\nEvaluating: {question}")

    start_time = time.perf_counter()

    # Run actual SupportSync application.
    output = run_supportsync(question)

    latency = time.perf_counter() - start_time

    answer = output["answer"]
    contexts = output["contexts"]
    retrieved_ids = output["chunk_ids"]

    if not answer:
        raise ValueError(
            f"SupportSync returned an empty answer for {item['id']}"
        )

    # Construct DeepEval test case.
    test_case = LLMTestCase(
        input=question,
        actual_output=answer,
        expected_output=item["expected_output"],
        retrieval_context=contexts,
        expected_context=item["expected_contexts"]
    )

    metric_results = {}

    # Evaluate using each metric.
    for metric in ALL_METRICS:

        try:
            metric.measure(test_case)

            metric_results[metric.__class__.__name__] = {
                "score": metric.score,
                "passed": metric.is_successful(),
                "reason": metric.reason
            }

        except Exception as error:

            metric_results[metric.__class__.__name__] = {
                "score": None,
                "passed": False,
                "reason": str(error)
            }

    # Ranking-based retrieval evaluation.
    ranking_results = calculate_retrieval_metrics(
        retrieved=retrieved_ids,
        relevant=item.get("relevant_chunk_ids", []),
        k=5
    )

    result = {
        "id": item["id"],
        "question": question,
        "expected_answer": item["expected_output"],
        "actual_answer": answer,
        "retrieved_contexts": contexts,
        "retrieved_chunk_ids": retrieved_ids,
        "latency_seconds": round(latency, 3),
        "deepeval_metrics": metric_results,
        "retrieval_metrics": ranking_results
    }

    return result


def calculate_summary(results):

    metric_names = [
        "FaithfulnessMetric",
        "AnswerRelevancyMetric",
        "ContextualPrecisionMetric",
        "ContextualRecallMetric",
        "ContextualRelevancyMetric",
        "GEval"
    ]

    summary = {}

    for metric_name in metric_names:

        scores = [
            result["deepeval_metrics"][metric_name]["score"]
            for result in results
            if result["deepeval_metrics"][metric_name]["score"]
            is not None
        ]

        summary[metric_name] = (
            round(sum(scores) / len(scores), 4)
            if scores else None
        )

    summary["average_latency_seconds"] = round(
        sum(r["latency_seconds"] for r in results) / len(results),
        3
    ) if results else None

    for metric_name in [
        "hit_rate",
        "precision",
        "recall",
        "mrr",
        "ndcg"
    ]:

        scores = [
            r["retrieval_metrics"][metric_name]
            for r in results
            if r["retrieval_metrics"][metric_name] is not None
        ]

        summary[metric_name] = (
            round(sum(scores) / len(scores), 4)
            if scores else None
        )

    return summary


def main():

    dataset = load_dataset()

    results = []

    print("=" * 60)
    print("SUPPORTSYNC RAG EVALUATION")
    print("=" * 60)

    for item in dataset:

        try:
            result = evaluate_question(item)
            results.append(result)

            print("Evaluation completed:", item["id"])

        except Exception as error:

            print("Evaluation failed:", item["id"], error)

    summary = calculate_summary(results)

    final_report = {
        "total_questions": len(dataset),
        "successful_evaluations": len(results),
        "failed_evaluations": len(dataset) - len(results),
        "summary": summary,
        "individual_results": results
    }

    output_file = RESULTS_DIR / "evaluation_report.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            final_report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    for name, score in summary.items():

        print(f"{name}: {score}")

    print("\nReport saved at:", output_file)


if __name__ == "__main__":
    main()