from typing import Literal

from pydantic import BaseModel, Field

class LLMRequest(BaseModel):

    provider: Literal[
        "openai",
        "gemini",
        "anthropic",
        "groq",
    ]

    prompt: str = Field(
        min_length=1,
        description="User prompt sent to the LLM",
    )

    model: str | None = None

    temperature: float = Field(
        default=0.7,
        ge=0,
        le=1,
        description="Controls response randomness",
    )    

    max_output_tokens: int = Field(
        default=1000,
        gt=0,
        description="Maximum generated output tokens",
    )
