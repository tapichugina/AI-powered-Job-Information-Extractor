from openai import OpenAI

from app.config import get_settings
from app.schemas import Job_Information, JobRequest
import mlflow


settings = get_settings()

client = OpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    timeout=settings.openai_timeout,
    max_retries=settings.openai_max_retries
)

@mlflow.trace
def extract_job_information(
        vacancy,
        prompt_uri=settings.prompt_uri,
        model=settings.openai_model,
        reasoning_effort=settings.openai_reasoning_effort
    ):

    

    request_params = {
        "model": model,
        "input": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": vacancy,
            }
        ],
        "text_format": Job_Information
    }

    if reasoning_effort is not None:
        request_params["reasoning"] = {"effort": reasoning_effort}

    response = client.responses.parse(**request_params)


    return response.output_parsed
