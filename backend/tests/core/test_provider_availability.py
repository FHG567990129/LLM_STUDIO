import pytest

from app.core.provider_availability import (
    is_provider_configured,
)

@pytest.mark.parametrize(
    "provider",
    ["openai", "gemini", "anthropic", "groq"],
)
def test_provider_is_configured(provider):
    assert is_provider_configured(
        provider=provider,
        api_key="test-api-key",
    )

def test_missing_api_key():
    assert not is_provider_configured(
        provider="gemini",
        api_key=None,
    )

def test_empty_api_key():
    assert not is_provider_configured(
        provider="gemini",
        api_key="   ",
    )

def test_unsupported_provider():
    assert not is_provider_configured(
        provider="unknown",
        api_key="test-api-key",
    )            

def test_custom_model():
    assert is_provider_configured(
        provider="gemini",
        api_key="test-api-key",
        model="custom-model",
    )
