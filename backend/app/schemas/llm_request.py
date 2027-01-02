from typing import Literal

from pydantic import BaseModel, Field,field_validator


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

    model: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="Optional provider model name",
    )

    temperature: float = Field(
        default=0.7,
        ge=0,
        le=1,
        description="Controls response randomness",
    )    

    max_output_tokens: int = Field(
        default=1000,
        gt=0,
        le=8192,
        description="Maximum generated output tokens",
    )

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Prompt cannot be empty or whitespace only.")

        return value
    
    @field_validator("model")
    @classmethod
    def validate_model(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()

            if not value:
               raise ValueError("Model name cannot be empty.")

        return value 