
from types import SimpleNamespace
from unittest.mock import MagicMock

from app.providers.openai import OpenAIProvider
from app.schemas.llm_response import LLMResponse


def test_openai_generate_returns_standard_response(monkeypatch):

    mock_client = MagicMock()

    mock_client.responses.create.return_value = SimpleNamespace(
        output_text="Python is a programming language.",
        usage=SimpleNamespace(
            input_tokens=10,
            output_tokens=8,
            total_tokens=18,
        ),
    )

    monkeypatch.setattr(
        "app.providers.openai.OpenAI",
        lambda api_key: mock_client,
    )

    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="gpt-4.1-mini",
    )

    result = provider.generate(
        prompt="Explain Python.",
        temperature=0.7,
        max_output_tokens=100,
    )

    assert isinstance(result, LLMResponse)
    assert result.provider == "openai"
    assert result.model == "gpt-4.1-mini"
    assert result.content == "Python is a programming language."

    assert result.input_tokens == 10
    assert result.output_tokens == 8
    assert result.total_tokens == 18
    assert result.latency_ms >= 0

    mock_client.close.assert_called_once()


def test_openai_rejects_empty_prompt():

    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="gpt-4.1-mini",
    )

    try:
        provider.generate("")
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Prompt cannot be empty."
