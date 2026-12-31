
from app.providers import (
    GeminiProvider,
    OpenAIProvider,
    AnthropicProvider,
    GroqProvider,
)

from app.core.model_config import get_default_model
from app.core.provider_availability import is_provider_configured


class ProviderFactory:

    _providers = {
        "gemini": GeminiProvider,
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "groq": GroqProvider,
    }

    @classmethod
    def create_provider(
        cls,
        provider: str,
        api_key: str,
        model: str | None = None,
    ):
        provider_name = provider.strip().lower()

        provider_class = cls._providers.get(provider_name)

        if provider_class is None:
            raise ValueError(
                f"Unsupported provider: {provider}"
            )

        selected_model = model or get_default_model(provider_name)

        configured = is_provider_configured(
            provider=provider_name,
            api_key=api_key,
            model=selected_model,
        )

        if not configured:
            raise ValueError(
                f"Provider {provider_name} is not configured "
                "with a valid API key and model."
            )

        return provider_class(
            api_key=api_key,
            model=selected_model,
        )
