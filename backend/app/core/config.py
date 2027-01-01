
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    app_name: str = "LLM Studio"
    environment: str = "development"

    # Database configuration
    database_url: str | None = None

    # OpenAI
    openai_api_key: str | None = None
    openai_model: str | None = None

    # Gemini
    gemini_api_key: str | None = None
    gemini_model: str | None = None

    # Anthropic
    anthropic_api_key: str | None = None
    anthropic_model: str | None = None

    # Groq
    groq_api_key: str | None = None
    groq_model: str | None = None

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    api_key_encryption_key: str

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
