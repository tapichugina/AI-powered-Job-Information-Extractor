from pathlib import Path

from pydantic import SecretStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):

    # Application settings
    app_name: str = "Job Information Extractor"
    app_version: str = "0.1.0"
    debug: bool = False

    # OpenAI settings
    openai_api_key: SecretStr
    openai_model: str 
    openai_reasoning_effort: str | None = None
    openai_timeout: float = Field(default=30.0, gt=0)
    openai_max_retries: int = Field(default=2, ge=0)



    # MLflow settings
    mlflow_tracking_uri: str
    mlflow_experiment_name: str

    # Promt
    prompt_uri: str

    # Configuration
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
