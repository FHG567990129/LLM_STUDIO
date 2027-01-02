import pytest
from pydantic import ValidationError

from app.schemas.llm_request import LLMRequest


def test_valid_request():
    request = LLMRequest(
        provider="gemini",
        prompt="Hello",
    )

    assert request.provider == "gemini"
    assert request.prompt == "Hello"
    assert request.temperature == 0.7
    assert request.max_output_tokens == 1000


def test_prompt_whitespace_is_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(provider="gemini", prompt="   ")


def test_unsupported_provider_is_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(provider="unknown", prompt="Hello")


def test_temperature_above_limit_is_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            temperature=1.5,
        )


def test_temperature_below_limit_is_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            temperature=-0.1,
        )


def test_zero_output_tokens_are_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            max_output_tokens=0,
        )


def test_output_tokens_above_limit_are_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            max_output_tokens=9000,
        )


def test_empty_model_name_is_rejected():
    with pytest.raises(ValidationError):
        LLMRequest(
            provider="gemini",
            prompt="Hello",
            model="   ",
        )


def test_prompt_whitespace_is_trimmed():
    request = LLMRequest(
        provider="gemini",
        prompt="  Hello  ",
    )

    assert request.prompt == "Hello"


def test_model_whitespace_is_trimmed():
    request = LLMRequest(
        provider="gemini",
        prompt="Hello",
        model="  gemini-model  ",
    )

    assert request.model == "gemini-model"