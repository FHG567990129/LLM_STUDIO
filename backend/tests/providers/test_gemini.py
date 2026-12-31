
import os

import pytest
from dotenv import load_dotenv

from app.providers.gemini import GeminiProvider
from app.schemas.llm_response import LLMResponse

load_dotenv()

@pytest.mark.skipif(
    os.getenv("RUN_LIVE_GEMINI") != "1",
    reason="Live Gemini integration test is disabled.",
)

def test_gemini_generate_returns_standard_response():

    provider = GeminiProvider(
        api_key=os.getenv("GEMINI_API_KEY"),
        model=os.getenv("GEMINI_MODEL"),
    )

    result = provider.generate(
        prompt="Explain Python in two simple sentences.",
        temperature=0.7,
        max_output_tokens=100,
    )

    assert isinstance(result, LLMResponse)
    assert result.provider == "gemini"
    assert result.model == "gemini-3.5-flash-lite"
    assert len(result.content) > 0
    assert result.latency_ms >= 0

    assert result.input_tokens is None or result.input_tokens >= 0
    assert result.output_tokens is None or result.output_tokens >= 0
    assert result.total_tokens is None or result.total_tokens >= 0
