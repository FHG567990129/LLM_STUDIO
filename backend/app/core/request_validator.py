from app.schemas.llm_request import LLMRequest
from app.core.model_config import (
    SUPPORTED_PROVIDERS,
    get_default_model,
)

MAX_OUTPUT_TOKEN_LIMIT = 8192

def validate_llm_request(request: LLMRequest) -> LLMRequest:

    provider = request.provider.strip().lower()

    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(
            f"Unsupported provider: {provider}"
        )

    if request.temperature < 0 or request.temperature > 1:
        raise ValueError(
            "Temperature must be between 0 and 1."
        )

    if request.max_output_tokens > MAX_OUTPUT_TOKEN_LIMIT:
        raise ValueError(
            f"Maximum output tokens cannot exceed "
            f"{MAX_OUTPUT_TOKEN_LIMIT}."
        )

    if request.model is not None and not request.model.strip():
        raise ValueError("Model name cannot be empty.")

    if request.model is None:
        get_default_model(provider)

    return request
