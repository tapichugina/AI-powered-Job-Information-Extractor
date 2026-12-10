
from datetime import datetime, timezone
from evaluation.evaluate import run_one_experiment
import mlflow


CONFIGURATION={
        "model": "gpt-6-luna",
        "reasoning_effort": "none"
    }
DATASET_PATH = (
    "evaluation/datasets/development/v2.0.0/develompment_dataset.jsonl"
)
PROMPTS_URI=[
    "prompts:/job-information-extraction/1",
    "prompts:/job-information-extraction/2",
    "prompts:/job-information-extraction/3"    
]




def main():
    run_ids = {}
    
    
    benchmark_id = datetime.now(timezone.utc).strftime("benchmark_%Y%m%d_%H%M%S__UTC")
    model=CONFIGURATION["model"]
    effort =CONFIGURATION["reasoning_effort"]
    effort_label = (effort if effort is not None else "not_applicable")
        
    for prompt_uri in PROMPTS_URI:
        version = int(prompt_uri.rsplit("/", 1)[-1])
        run_name = f"{model}_{effort_label}_prompt_v{version}"
    
        print(f"Evaluating: {run_name}")
        print(f"\nEvaluating model: {model}_{effort}")

    
        run_id = run_one_experiment(
                    model=model,
                    dataset_path=DATASET_PATH,
                    prompt_uri=prompt_uri,
                    run_name=run_name,
                    benchmark_id=benchmark_id,
                    reasoning_effort=effort
                )
    
        run_ids[run_name] = run_id

    print("\nBenchmark completed")
    for run_name, run_id in run_ids.items():
        print(f"{run_name}: {run_id}")


if __name__ == "__main__":
    main()