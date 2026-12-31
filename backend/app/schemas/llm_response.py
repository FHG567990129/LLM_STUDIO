
from pydantic import BaseModel, Field


class LLMResponse(BaseModel):

    provider: str
    model: str
    content: str

    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    total_tokens: int | None = Field(default=None, ge=0)

    latency_ms: float | None = Field(default=None, ge=0)
