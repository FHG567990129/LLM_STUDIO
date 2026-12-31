
from app.providers.exceptions import (
    ProviderError,
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderQuotaError,
    ProviderTimeoutError,
    ProviderModelError,
    ProviderUnavailableError,
    ProviderRequestError,
)


def test_provider_error_contains_message_and_provider():

    error = ProviderError(
        message="Something went wrong.",
        provider="gemini",
    )

    assert error.message == "Something went wrong."
    assert error.provider == "gemini"


def test_provider_errors_inherit_from_base_exception():

    errors = [
        ProviderAuthenticationError("Invalid key", "openai"),
        ProviderRateLimitError("Rate limit exceeded", "groq"),
        ProviderQuotaError("Quota exceeded", "gemini"),
        ProviderTimeoutError("Request timed out", "anthropic"),
        ProviderModelError("Model unavailable", "openai"),
        ProviderUnavailableError("Service unavailable", "groq"),
        ProviderRequestError("Invalid request", "gemini"),
    ]

    for error in errors:
        assert isinstance(error, ProviderError)
        assert isinstance(error, Exception)
