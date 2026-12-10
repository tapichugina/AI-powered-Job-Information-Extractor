from pathlib import Path
import mlflow
from app.config import get_settings


settings = get_settings()
experiment_name=settings.mlflow_experiment_name

prompt_name="prompts_v3.py"
prompt_version='v3'
message="few-shot detailed"
task="few-shot detailed"

PROMPT_PATH = (
    Path(__file__).resolve().parent / prompt_name
)


def main():

    mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
    mlflow.set_experiment(settings.mlflow_experiment_name)

    system_prompt = PROMPT_PATH.read_text(encoding="utf-8")

    prompt = mlflow.genai.register_prompt(
        name=experiment_name,
        template=system_prompt,
        commit_message=message,
        tags={
            "task":task,
            "schema_version": "v2",
            "prompt_version": prompt_version}    
    )

    print("Prompt name:", prompt.name)
    print("Registry version:", prompt.version)


if __name__ == "__main__":
    main()

# poetry run python -m prompts.register_prompt