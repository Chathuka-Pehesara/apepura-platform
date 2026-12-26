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
