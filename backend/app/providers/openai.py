
import time

from openai import OpenAI

from app.providers.base import BaseLLMProvider
from app.schemas.llm_response import LLMResponse
from app.providers.error_handler import normalize_provider_error


class OpenAIProvider(BaseLLMProvider):

    provider_name = "openai"

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 1000,
    ) -> LLMResponse:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        client = OpenAI(api_key=self.api_key)

        start_time = time.perf_counter()

        
        try:
            response = client.responses.create(
                model=self.model,
                input=prompt,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )

            latency_ms = (time.perf_counter() - start_time) * 1000
            usage = response.usage

            return LLMResponse(
                provider=self.provider_name,
                model=self.model,
                content=response.output_text or "",
                input_tokens=usage.input_tokens if usage else None,
                output_tokens=usage.output_tokens if usage else None,
                total_tokens=usage.total_tokens if usage else None,
                latency_ms=latency_ms,
            )

        except Exception as error:
            raise normalize_provider_error(
                error, self.provider_name
            ) from None

        finally:
            client.close()
