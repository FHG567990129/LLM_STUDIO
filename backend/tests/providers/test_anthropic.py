from types import SimpleNamespace
from unittest.mock import MagicMock

from app.providers.anthropic import AnthropicProvider
from app.schemas.llm_response import LLMResponse

def test_anthropic_generate_returns_standard_response(monkeypatch):
    mock_client = MagicMock()

    mock_client.messages.create.return_value = SimpleNamespace(
        content=[
            SimpleNamespace(
                type="text",
                text="Python is a programming language.",
            )
        ],
        usage=SimpleNamespace(
            input_tokens=12,
            output_tokens=9,
        ),
    )

    monkeypatch.setattr(
        "app.providers.anthropic.Anthropic",
        lambda api_key: mock_client,
    )

    provider = AnthropicProvider(
        api_key="fake-test-key",
        model="claude-test-model",
    )

    result = provider.generate(
        prompt="Explain Python.",
        temperature=0.7,
        max_output_tokens=100,
    )

    assert isinstance(result, LLMResponse)
    assert result.provider == "anthropic"
    assert result.model == "claude-test-model"
    assert result.content == "Python is a programming language."

    assert result.input_tokens == 12
    assert result.output_tokens == 9
    assert result.total_tokens == 21
    assert result.latency_ms >= 0

    mock_client.close.assert_called_once()

    def test_anthropic_rejects_empty_prompt():

     provider = AnthropicProvider(
         api_key="fake-test-key",
         model="claude-test-model",
        )
     try:
         provider.generate("")
         assert False, "Expected ValueError"
     except ValueError as error:
         assert str(error) == "Prompt cannot be empty."

