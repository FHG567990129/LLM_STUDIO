
import pytest

from app.providers.factory import ProviderFactory
from app.providers.gemini import GeminiProvider
from app.providers.openai import OpenAIProvider
from app.providers.anthropic import AnthropicProvider
from app.providers.groq import GroqProvider


@pytest.mark.parametrize(
    "provider_name, expected_class",
    [
        ("gemini", GeminiProvider),
        ("openai", OpenAIProvider),
        ("anthropic", AnthropicProvider),
        ("groq", GroqProvider),
    ],
)
def test_factory_creates_correct_provider(
    provider_name,
    expected_class,
):
    provider = ProviderFactory.create_provider(
        provider=provider_name,
        api_key="fake-test-key",
        model="test-model",
    )

    assert isinstance(provider, expected_class)


def test_factory_rejects_unsupported_provider():
    with pytest.raises(ValueError):
        ProviderFactory.create_provider(
            provider="unknown",
            api_key="fake-test-key",
            model="test-model",
        )


def test_factory_accepts_uppercase_provider():
    provider = ProviderFactory.create_provider(
        provider="GEMINI",
        api_key="fake-test-key",
        model="test-model",
    )

    assert isinstance(provider, GeminiProvider)


def test_factory_rejects_missing_api_key():
    with pytest.raises(ValueError):
        ProviderFactory.create_provider(
            provider="gemini",
            api_key="",
            model="test-model",
        )


def test_factory_accepts_custom_model():
    provider = ProviderFactory.create_provider(
        provider="gemini",
        api_key="fake-test-key",
        model="custom-test-model",
    )

    assert provider.model == "custom-test-model"


def test_factory_creates_independent_user_providers():
    user_a = ProviderFactory.create_provider(
        provider="gemini",
        api_key="user-a-test-key",
        model="test-model",
    )

    user_b = ProviderFactory.create_provider(
        provider="gemini",
        api_key="user-b-test-key",
        model="test-model",
    )

    assert user_a is not user_b
    assert user_a.api_key == "user-a-test-key"
    assert user_b.api_key == "user-b-test-key"
