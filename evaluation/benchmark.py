from evaluation.evaluate import run_one_experiment
from pathlib import Path
from datetime import datetime, timezone
import json


CONFIGURATIONS = [
    {
        "model": "gpt-4.1-mini",
        "reasoning_effort": None
    },
    {
        "model": "gpt-6-luna",
        "reasoning_effort": "none"
    },
    {
        "model": "gpt-6-luna",
        "reasoning_effort": "low"
    },
    {
        "model": "gpt-6-luna",
        "reasoning_effort": "medium"
    },
    {
        "model": "gpt-6-luna",
        "reasoning_effort": "high"
    }
]

DATASET_PATH = (
    "evaluation/datasets/development/v2.0.0/develompment_dataset.jsonl"
)

PROMPT_PATH=("app/prompts_v3.py")

def main():
    run_ids = {}


    benchmark_id = datetime.now(timezone.utc).strftime("benchmark_%Y%m%d_%H%M%S_%f")

    for model in MODELS:

        print(f"\nEvaluating model: {model}")

        run_id = run_one_experiment(
                model=model,
                dataset_path=DATASET_PATH,
                prompt_path=PROMPT_PATH,
                run_name=f"benchmark_v1_{model}",
                benchmark_id=benchmark_id
            )

        run_ids[model] = run_id


    print("\nBenchmark completed")
        
    for model, run_id in run_ids.items():
            print(f"{model}: {run_id}")




if __name__ == "__main__":
    main()