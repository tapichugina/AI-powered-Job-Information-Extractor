from evaluation.dataset import load_dataset
from evaluation.metrics import exact_match, normalized_exact_match, list_metrics
from app.llm_extractor import extract_job_information
import json
from pathlib import Path
from statistics import mean
import traceback

import time

SALARY_FIELDS = [
    "salary_min_amount",
    "salary_max_amount",
    "salary_currency",
    "salary_period"
]

def evaluate_prediction(prediction: dict, expected: dict) -> dict:
    scores = {
        "job_title_accuracy": normalized_exact_match(
            prediction["job_title"],
            expected["job_title"]
        ),
        "vacancy_language_accuracy": exact_match(
            prediction["vacancy_language"],
            expected["vacancy_language"]
        ),
        "company_accuracy": normalized_exact_match(
            prediction["company"],
            expected["company"]
        )
    }

    # Evaluate list fields
    for field in ["location", "work_mode", "employment_type"]:
        metrics = list_metrics(prediction[field], expected[field])

        for metric_name, value in metrics.items():
            scores[f"{field}_{metric_name}"] = value

    # Evaluate individual salary fields
    for field in SALARY_FIELDS:
        scores[f"{field}_accuracy"] = exact_match(
            prediction[field],
            expected[field]
        )

    # Evaluate overall salary correctness
    scores["salary_accuracy"] = float(
        all(
            scores[f"{field}_accuracy"] == 1.0
            for field in SALARY_FIELDS
        )
    )

    return scores



def evaluate_dataset(dataset: list[dict]) -> list[dict]:

    results = []

    for example in dataset:
        print(f"Evaluating example {example['id']}")
        start = time.perf_counter()

        try:
            result = extract_job_information(example["inputs"]["text"])
            prediction = result.model_dump()
            latency = time.perf_counter() - start

            scores = evaluate_prediction(prediction,example["expected_response"])

            results.append({
                "id": example["id"],
                "status": "success",
                "prediction": prediction,
                "expected": example["expected_response"],
                "scores": scores,
                "latency_seconds": latency
            })

        except Exception as exc:

            results.append({
                "id": example["id"],
                "status": "failed",
                "error": str(exc),
                "vacancy_text": example["inputs"]["text"],
                "expected_response":example["expected_response"],
                "latency_seconds": time.perf_counter() - start,
                "traceback": traceback.format_exc()
            })

    return results





def aggregate_metrics(results: list[dict]) -> dict:

    successful = [result for result in results if result["status"] == "success"]

    summary = {
        "total_examples": len(results),
        "successful_examples": len(successful),
        "failed_examples": len(results) - len(successful),
        "success_rate": (
            len(successful) / len(results)
            if results else 0.0
        )
    }

    if not successful:
        return summary

    metric_names = successful[0]["scores"].keys()

    for metric in metric_names:
        summary[metric] = mean(result["scores"][metric] for result in successful)

    summary["mean_latency_seconds"] = mean(result["latency_seconds"]for result in successful)

    return summary


def save_results(results: list[dict], summary: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "summary": summary,
        "results": results
    }

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False
        )

def main():
    dataset = load_dataset("evaluation/datasets/jobs_eval_v2.jsonl")
    results = evaluate_dataset(dataset)
    summary = aggregate_metrics(results)

    save_results(results,summary,"evaluation/results/baseline_v2.json")

    print(json.dumps(summary,indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()