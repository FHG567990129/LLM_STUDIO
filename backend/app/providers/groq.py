import time

from groq import Groq

from app.providers.base import BaseLLMProvider
from app.schemas.llm_response import LLMResponse
from app.providers.error_handler import normalize_provider_error

class GroqProvider(BaseLLMProvider):

    provider_name = "groq"

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 1000,
    ) -> LLMResponse:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        client = Groq(api_key=self.api_key)
        start_time = time.perf_counter()

        
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_output_tokens,
            )

            latency_ms = (time.perf_counter() - start_time) * 1000
            usage = response.usage

            return LLMResponse(
                provider=self.provider_name,
                model=self.model,
                content=response.choices[0].message.content or "",
                input_tokens=usage.prompt_tokens if usage else None,
                output_tokens=usage.completion_tokens if usage else None,
                total_tokens=usage.total_tokens if usage else None,
                latency_ms=latency_ms,
            )

        except Exception as error:
            raise normalize_provider_error(
                error, self.provider_name
            ) from None

        finally:
            client.close()
