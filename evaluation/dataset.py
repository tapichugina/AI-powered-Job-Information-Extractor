import json
from pathlib import Path


def load_dataset(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as file:
        data = []

        for line in file:
            if line.strip():
                parsed_line = json.loads(line)
                data.append(parsed_line)
    return data


import json
from pathlib import Path


def to_mlflow_dataset(
    dataset: list[dict],
    output_path: Path
) -> list[dict]:

    new_dataset = []

    for example in dataset:
        new_dataset.append(
            {
                "inputs": example["inputs"],
                "expectations": {
                    "expected_response": example["expected_response"],
                    "example_id": example["id"]
                }
            })

    # Create output directory if it does not exist
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save dataset in JSONL format
    with output_path.open("w", encoding="utf-8") as f:
        for example in new_dataset:
            f.write(json.dumps(example, ensure_ascii=False) + "\n")

    return new_dataset


def main():
    dataset_path="/home/tatyana/Work/AI-powered-Job-Information-Extractor/evaluation/datasets/jobs_eval_v2.jsonl"
    dataset = load_dataset(dataset_path)
    output_path=Path("evaluation/datasets/jobs_eval_mlflow_v3.jsonl")
    mlflow_dataset = to_mlflow_dataset(dataset,output_path)

if __name__ == "__main__":
    main()