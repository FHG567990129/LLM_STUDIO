from app.core.config import settings

DEFAULT_MODELS = {
    "openai": settings.openai_model,
    "gemini": settings.gemini_model,
    "anthropic": settings.anthropic_model,
    "groq": settings.groq_model,
}

SUPPORTED_PROVIDERS = tuple(DEFAULT_MODELS.keys())

def get_default_model(provider: str):

    provider = provider.strip().lower()
    if provider not in DEFAULT_MODELS:
        raise ValueError(f"Unsupported provider: {provider}")

    model = DEFAULT_MODELS[provider]

    if not model or not model.strip():
        raise ValueError(
            f"No default model configured for {provider}"
        )

    return model
