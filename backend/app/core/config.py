'''
            Loads and validates configuration
'''
from pathlib import Path
from pydantic_settings import BaseSettings,SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):

    app_name: str = "LLM Studio"
    environment: str = "development"

    
    openai_api_key: str | None = None
    openai_model: str | None = None

    gemini_api_key: str | None = None
    gemini_model: str | None = None

    anthropic_api_key: str | None = None
    anthropic_model: str | None = None

    groq_api_key: str | None = None
    groq_model: str | None = None

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()
