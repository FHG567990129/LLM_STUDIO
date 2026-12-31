
import pytest
from pydantic import ValidationError

from app.providers.base import BaseLLMProvider
from app.schemas.llm_response import LLMResponse


class DummyProvider(BaseLLMProvider):
    """
    A fake provider used only for testing.
    """

    provider_name = "dummy"

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 1000,
    ) -> LLMResponse:

        return LLMResponse(
            provider=self.provider_name,
            model=self.model,
            content=f"Test response for: {prompt}",
        )


# Test 1: Abstract base class cannot be instantiated
def test_base_provider_cannot_be_instantiated():
    with pytest.raises(TypeError):
        BaseLLMProvider(
            api_key="test-key",
            model="test-model"
        )


# Test 2: Child provider can generate a response
def test_child_provider_can_generate():
    provider = DummyProvider(
        api_key="test-key",
        model="test-model",
    )

    response = provider.generate("Hello")

    assert response.provider == "dummy"
    assert response.model == "test-model"
    assert response.content == "Test response for: Hello"


# Test 3: Missing API key is rejected
def test_missing_api_key_is_rejected():
    with pytest.raises(ValueError):
        DummyProvider(
            api_key="",
            model="test-model"
        )


# Test 4: Negative token count is rejected
def test_negative_token_count_is_rejected():
    with pytest.raises(ValidationError):
        LLMResponse(
            provider="dummy",
            model="test-model",
            content="Hello",
            input_tokens=-5,
        )
