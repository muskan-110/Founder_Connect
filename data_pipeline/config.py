"""Pipeline configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PipelineSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parents[1] / "backend" / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = ""
    openrouter_api_key: str | None = None
    openrouter_model: str = "openai/gpt-4o-mini"
    request_timeout_seconds: float = Field(default=15.0, ge=1.0)
    max_pages_per_domain: int = Field(default=8, ge=1, le=30)
    request_rate_limit_seconds: float = Field(default=1.0, ge=0.1)


@lru_cache
def get_pipeline_settings() -> PipelineSettings:
    return PipelineSettings()
