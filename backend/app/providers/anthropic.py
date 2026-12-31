import time
from anthropic import Anthropic

from app.providers.base import BaseLLMProvider
from app.schemas.llm_response import LLMResponse
from app.providers.error_handler import normalize_provider_error

class AnthropicProvider(BaseLLMProvider):

    provider_name = "anthropic"

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 1000,
    ) -> LLMResponse:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        
        client = Anthropic(api_key=self.api_key)

        start_time = time.perf_counter()

        
        try:
            response = client.messages.create(
                model=self.model,
                max_tokens=max_output_tokens,
                temperature=temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )

            latency_ms = (time.perf_counter() - start_time) * 1000

            content = "\n".join(
                block.text
                for block in response.content
                if block.type == "text"
            )

            usage = response.usage

            input_tokens = usage.input_tokens if usage else None
            output_tokens = usage.output_tokens if usage else None

            total_tokens = (
                input_tokens + output_tokens
                if input_tokens is not None and output_tokens is not None
                else None
            )

            return LLMResponse(
                provider=self.provider_name,
                model=self.model,
                content=content,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                latency_ms=latency_ms,
            )

        except Exception as error:
            raise normalize_provider_error(
                error, self.provider_name
            ) from None

        finally:
            client.close()


