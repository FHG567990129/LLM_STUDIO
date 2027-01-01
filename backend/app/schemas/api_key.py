from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ProviderName = Literal[
    "openai",
    "gemini",
    "anthropic",
    "groq",
]

class APIKeyCreate(BaseModel):
    provider: ProviderName
    api_key: str = Field(min_length=1, max_length=500)

class APIKeyResponse(BaseModel):
    id: int
    provider: ProviderName
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)