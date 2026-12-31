from app.core.model_config import (
    SUPPORTED_PROVIDERS,
    get_default_model,
)

def is_provider_configured(
    provider: str,
    api_key: str | None,
    model: str | None = None,
):
    provider = provider.strip().lower()

    if provider not in SUPPORTED_PROVIDERS:
        return False

    if not api_key or not api_key.strip():
        return False

    selected_model = model or get_default_model(provider)

    if not selected_model or not selected_model.strip():
        return False

    return True