"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated runtime settings."""

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///./founderconnect.db"
    frontend_url: str = "http://localhost:5173,http://127.0.0.1:5173"
    app_env: str = "development"
    supabase_url: str | None = None
    supabase_jwt_issuer: str | None = None
    supabase_jwt_audience: str = "authenticated"
    supabase_jwt_secret: str | None = None
    resume_storage_dir: str = "storage/resumes"
    resume_max_bytes: int = 5 * 1024 * 1024
    match_skill_weight: float = 0.35
    match_industry_weight: float = 0.25
    match_education_weight: float = 0.15
    match_experience_weight: float = 0.15
    match_text_weight: float = 0.10
    openrouter_api_key: str | None = None
    openrouter_model: str = "openai/gpt-4o-mini"
    openrouter_timeout_seconds: float = 30.0
    openrouter_max_retries: int = 2
    email_test_provider: str = "none"
    email_test_from_address: str | None = None
    resend_api_key: str | None = None

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_url.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
