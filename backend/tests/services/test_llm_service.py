
from unittest.mock import MagicMock

import pytest

from app.schemas.llm_request import LLMRequest
from app.schemas.llm_response import LLMResponse
from app.services.llm_service import generate_llm_response
from app.providers.factory import ProviderFactory


def test_generate_llm_response_success(monkeypatch):
    
    expected_response = LLMResponse(
        provider="gemini",
        model="test-model",
        content="Artificial Intelligence is...",
        input_tokens=10,
        output_tokens=20,
        total_tokens=30,
        latency_ms=150.0,
    )

    
    fake_provider = MagicMock()
    fake_provider.generate.return_value = expected_response

    
    factory_mock = MagicMock(return_value=fake_provider)

    monkeypatch.setattr(
        ProviderFactory,
        "create_provider",
        factory_mock,
    )

    request = LLMRequest(
        provider="gemini",
        prompt="Explain AI",
        model="test-model",
        temperature=0.7,
        max_output_tokens=500,
    )

    result = generate_llm_response(
        request=request,
        api_key="fake-test-key",
    )

    assert result == expected_response

    factory_mock.assert_called_once_with(
        provider="gemini",
        api_key="fake-test-key",
        model="test-model",
    )

    fake_provider.generate.assert_called_once_with(
        prompt="Explain AI",
        temperature=0.7,
        max_output_tokens=500,
    )


def test_generate_llm_response_rejects_invalid_request():
    with pytest.raises(ValueError):
        LLMRequest(
            provider="gemini",
            prompt="Explain AI",
            max_output_tokens=9000,
        )

    with pytest.raises(ValueError):
        generate_llm_response(
           LLMRequest=LLMRequest(
                provider="gemini",
                prompt="Explain AI",
                max_output_tokens=9000,
            ),
            api_key="fake-test-key",
        )


def test_generate_llm_response_propagates_provider_error(
    monkeypatch,
):
    fake_provider = MagicMock()

    fake_provider.generate.side_effect = RuntimeError(
        "Simulated provider failure"
    )

    monkeypatch.setattr(
        ProviderFactory,
        "create_provider",
        lambda **kwargs: fake_provider,
    )

    request = LLMRequest(
        provider="gemini",
        prompt="Explain AI",
        model="test-model",
    )

    with pytest.raises(RuntimeError):
        generate_llm_response(
            request=request,
            api_key="fake-test-key",
        )
