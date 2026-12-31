
import time

from google import genai
from google.genai import types

from app.providers.base import BaseLLMProvider
from app.schemas.llm_response import LLMResponse
from app.providers.error_handler import normalize_provider_error


class GeminiProvider(BaseLLMProvider):

    provider_name = "gemini"

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 1000,
    ) -> LLMResponse:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        client = genai.Client(api_key=self.api_key)

        start_time = time.perf_counter()

        
        try:
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                ),
            )

            latency_ms = (time.perf_counter() - start_time) * 1000
            usage = response.usage_metadata

            return LLMResponse(
                provider=self.provider_name,
                model=self.model,
                content=response.text or "",
                input_tokens=(
                    usage.prompt_token_count if usage else None
                ),
                output_tokens=(
                    usage.candidates_token_count if usage else None
                ),
                total_tokens=(
                    usage.total_token_count if usage else None
                ),
                latency_ms=latency_ms,
            )

        except Exception as error:
            raise normalize_provider_error(
                error, self.provider_name
            ) from None

        finally:
            client.close()

