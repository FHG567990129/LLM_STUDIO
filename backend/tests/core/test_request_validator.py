import pytest

from app.schemas.llm_request import LLMRequest
from app.core.request_validator import validate_llm_request

def test_valid_request():
    request = LLMRequest(
        provider="gemini",
        prompt="Explain AI",
    )

    result = validate_llm_request(request)

    assert result == request

def test_temperature_outside_range():
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            temperature=1.5,
        )

def test_output_tokens_above_application_limit():
    request = LLMRequest(
        provider="gemini",
        prompt="Hello",
        max_output_tokens=9000,
    )

    with pytest.raises(ValueError):
        validate_llm_request(request)

def test_empty_model_rejected():
    request = LLMRequest(
        provider="gemini",
        prompt="Hello",
        model="   ",
    )

    with pytest.raises(ValueError):
        validate_llm_request(request)

def test_default_model_is_used_when_model_missing():
    request = LLMRequest(
        provider="gemini",
        prompt="Hello",
    )

    result = validate_llm_request(request)

    assert result.model is None
       

