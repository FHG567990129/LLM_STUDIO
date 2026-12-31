from types import SimpleNamespace
from unittest.mock import MagicMock

from app.providers.groq import GroqProvider
from app.schemas.llm_response import LLMResponse

def test_groq_generate_returns_standard_response(monkeypatch):

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = (
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="Python is a programming language."
                    )
                )
            ],
            usage=SimpleNamespace(
                prompt_tokens=10,
                completion_tokens=8,
                total_tokens=18,
            ),
        )
    )

    monkeypatch.setattr(
        "app.providers.groq.Groq",
        lambda api_key: mock_client,
    )

    provider = GroqProvider(
        api_key="fake-test-key",
        model="test-groq-model",
    )

    result = provider.generate(
        prompt="Explain Python.",
        temperature=0.7,
        max_output_tokens=100,
    )

    assert isinstance(result, LLMResponse)
    assert result.provider == "groq"
    assert result.model == "test-groq-model"
    assert result.content == "Python is a programming language."

    assert result.input_tokens == 10
    assert result.output_tokens == 8
    assert result.total_tokens == 18
    assert result.latency_ms >= 0

    mock_client.close.assert_called_once()

