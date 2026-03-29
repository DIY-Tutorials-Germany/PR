"""Application configuration via environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Neurolytics application settings loaded from environment."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://neurolytics:neurolytics@localhost:5432/neurolytics"
    DATABASE_URL_SYNC: str = "postgresql://neurolytics:neurolytics@localhost:5432/neurolytics"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Security
    SECRET_KEY: str = "change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60

    # Storage
    S3_BUCKET: str = ""
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "eu-central-1"
    UPLOAD_DIR: str = "/app/uploads"

    # Brain model
    USE_MOCK_MODEL: bool = True
    TRIBE_MODEL_PATH: str = "/app/ml/tribe_v2/weights"
    GPU_DEVICE: str = "cuda:0"

    # API
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost"]

    # LLM for recommendations
    ANTHROPIC_API_KEY: str = ""

    # Logging
    LOG_LEVEL: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
