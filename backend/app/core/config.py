"""Core application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Platform-wide configuration for Reality to Resolution."""

    model_config = SettingsConfigDict(
        env_file=_ROOT_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    platform_name: str = "Reality to Resolution"
    environment: str = "development"
    country_code: str = "LK"
    default_language: str = "en"
    supported_languages: str = "si,ta,en"
    ai_enabled: bool = False

    # LLM Provider switch: "gemini" | "ollama" | "groq" | "openrouter" | "openai_compatible"
    llm_provider: str = "ollama"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "qwen2.5:7b"
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"
    openrouter_api_key: str = ""
    openrouter_model: str = "meta-llama/llama-3.2-3b-instruct:free"
    openai_compat_base_url: str = ""
    openai_compat_api_key: str = ""
    openai_compat_model: str = ""

    api_v1_prefix: str = "/api/v1"
    cors_allowed_origins: str = "http://localhost:3000"

    database_url: str = (
        "postgresql+asyncpg://apepura:apepura_dev_password@localhost:5432/apepura_db"
    )
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str = "dev-only-insecure-secret-change-in-prod"  # noqa: S105
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    # Email / SMTP (optional for local dev; when disabled, OTP codes print to terminal)
    smtp_enabled: bool = False
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_use_tls: bool = True

    # Supabase Storage (for permanent image/evidence uploads)
    supabase_url: str = ""
    supabase_service_role_key: str = ""
    supabase_storage_bucket: str = "apepura-media"


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()


def validate_production_settings(cfg: Settings | None = None) -> list[str]:
    """Return configuration warnings/errors when running in production mode."""
    settings = cfg or get_settings()
    if settings.environment.lower() != "production":
        return []
    issues: list[str] = []
    weak_secrets = {
        "dev-only-insecure-secret-change-in-prod",
        "local-dev-change-me-use-at-least-32-random-bytes-here",
    }
    if settings.jwt_secret_key in weak_secrets or len(settings.jwt_secret_key) < 32:
        issues.append("JWT_SECRET_KEY must be a strong random value (32+ chars) in production.")
    if "*" in settings.cors_allowed_origins:
        issues.append("CORS_ALLOWED_ORIGINS must not use wildcard '*' in production.")
    if not settings.supabase_url or not settings.supabase_service_role_key:
        issues.append("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are required for photo uploads.")
    return issues
