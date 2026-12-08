from evaluation.dataset import load_dataset
from evaluation.metrics import exact_match, normalized_exact_match, list_metrics,evaluate_prediction
from evaluation.operational_metrics import evaluate_operational_metrics
from app.llm_extractor import extract_job_information
import json
from pathlib import Path
from statistics import mean
import traceback
import mlflow
from app.config import get_settings
import time

SALARY_FIELDS = [
    "salary_min_amount",
    "salary_max_amount",
    "salary_currency",
    "salary_period"
]

settings = get_settings()





def evaluate_dataset(
        dataset: list[dict],
        model,
        system_prompt,
        reasoning_effort=None) -> list[dict]:

    results = []

    for example in dataset:
        print(f"Evaluating example {example['id']}")
        start = time.perf_counter()

        try:
            result = extract_job_information(example["inputs"]["text"],system_prompt,model,reasoning_effort=reasoning_effort)
            prediction = result.model_dump()


            scores = evaluate_prediction(prediction,example["expected_response"])

            results.append({
                "id": example["id"],
                "status": "success",
                "prediction": prediction,
                "expected": example["expected_response"],
                "scores": scores
            })

        except Exception as exc:

            results.append({
                "id": example["id"],
                "status": "failed",
                "error": str(exc),
                "vacancy_text": example["inputs"]["text"],
                "expected_response":example["expected_response"],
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

def run_one_experiment(
        model,
        dataset_path,
        prompt_uri,
        run_name,
        benchmark_id=None,
        reasoning_effort=None):

    
    dataset = load_dataset(dataset_path)
    
    
    mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
    mlflow.set_experiment(settings.mlflow_experiment_name)
    # Enable automatic LLM tracing
    mlflow.openai.autolog()
    
    with mlflow.start_run(run_name=run_name):
        
        prompt = mlflow.genai.load_prompt(prompt_uri)
        system_prompt = prompt.template
        
        if benchmark_id is not None:
            mlflow.set_tag("benchmark_id", benchmark_id)
    
        # 1. Log experiment configuration
        mlflow.log_params({
            "model": model,
            "prompt_name": prompt.name,
            "prompt_registry_version": prompt.version,
            "prompt_uri": (f"prompts:/{prompt.name}/{prompt.version}"),
            "reasoning_effort": (reasoning_effort if reasoning_effort is not None else "not_applicable"),
            "prompt_version":Path(prompt_uri).name,
            "dataset_version":Path(dataset_path).name,
            "dataset_size": len(dataset),
            })
    
        # 2. Execute evaluation
        results = evaluate_dataset(dataset,model,system_prompt,reasoning_effort)
    
        # 3. Aggregate metrics
        summary = aggregate_metrics(results)
    
         # 4. Log metrics
        mlflow.log_metrics({
                key: value
                for key, value in summary.items()
                if isinstance(value, (int, float))
            })
    
        # 5. Log evaluation report
        mlflow.log_dict(
                {
                    "summary": summary,
                    "results": results
                },
                "evaluation/report.json"
            )
    
            # 6. Log evaluation dataset
        mlflow.log_artifact(
                dataset_path,
                artifact_path="dataset"
            )
    
        # 7. Ensure pending traces are exported
        mlflow.flush_trace_async_logging()
        run_id = mlflow.active_run().info.run_id
    
        # 8. Evaluate operational metrics
        operational_metrics, records = (
                evaluate_operational_metrics(run_id)
            )
    
        # 9. Log operational metrics
        mlflow.log_metrics(operational_metrics)
    
        # 10. Log detailed operational report
        mlflow.log_text(
                records.to_json(orient="records", indent=2),
                "evaluation/operational_report.json"
        )

        save_results(results,summary,f"evaluation/results/{run_name}_summary.json")
        print(json.dumps(summary,indent=2,ensure_ascii=False))

        return run_id
    




def main():
    model="gpt-4.1-mini"
    prompt_uri="prompts:/job-information-extraction/2"
    dataset_path="evaluation/datasets/jobs_eval_v2.jsonl"
    run_name="test_prompt_logging"
    run_id=run_one_experiment(model,dataset_path,prompt_uri,run_name)


if __name__ == "__main__":
    main()
