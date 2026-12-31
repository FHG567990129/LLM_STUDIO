import pytest
from pydantic import ValidationError

from app.schemas.llm_request import LLMRequest

def test_valid_llm_request():
    request = LLMRequest(
        provider="gemini",
        prompt="Explain artificial intelligence",
    )

    assert request.provider == "gemini"
    assert request.temperature == 0.7
    assert request.max_output_tokens == 1000

def test_invalid_provider_is_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="unknown",
            prompt="Hello",
        )

def test_empty_prompt_is_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="",
        )


@pytest.mark.parametrize("temperature", [-0.1, 1.1])
def test_invalid_temperature_is_rejected(temperature):
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            temperature=temperature,
        )        

@pytest.mark.parametrize("tokens", [0, -100])
def test_invalid_max_output_tokens_is_rejected(tokens):
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            max_output_tokens=tokens,
        )        