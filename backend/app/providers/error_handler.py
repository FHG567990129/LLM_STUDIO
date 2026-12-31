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


def normalize_provider_error(
    error: Exception,
    provider: str,
) -> ProviderError:

    if isinstance(error, ProviderError):
        return error

    error_name = type(error).__name__.lower()

    status_code = getattr(error, "status_code", None)

    if status_code is None:
        status_code = getattr(error, "status", None)

    internal_message = str(error).lower()

    error_code = str(
        getattr(error, "code", "")
    ).lower()

    combined = f"{error_name} {error_code} {internal_message}"

    if (
        isinstance(error, TimeoutError)
        or "timeout" in error_name
        or "connection" in error_name
    ):
         return ProviderTimeoutError(
            "The AI provider request timed out.",
            provider,
        )

    quota_keywords = (
        "insufficient_quota",
        "quota exceeded",
        "billing limit",
        "resource exhausted",
        "exceeded your current quota",
    )

    if any(keyword in combined for keyword in quota_keywords):
        return ProviderQuotaError(
            "The provider usage quota or billing limit was reached.",
            provider,
        )

    if status_code in (401, 403):
        return ProviderAuthenticationError(
            "Provider authentication failed. Check your API key and permissions.",
            provider,
        )

    if status_code == 429:
        return ProviderRateLimitError(
            "The provider rate limit was exceeded. Please try again later.",
            provider,
        )


    if status_code == 404:
        return ProviderModelError(
            "The selected model is unavailable or unsupported.",
            provider,
        )


    if status_code == 408:
        return ProviderTimeoutError(
            "The AI provider request timed out.",
            provider,
        )   

    if status_code == 400:
        return ProviderRequestError(
            "The provider rejected the request. Check your input and model settings.",
            provider,
        )

    if status_code in (500, 502, 503, 504) or (
        isinstance(status_code, int) and status_code >= 500
    ):
        return ProviderUnavailableError(
            "The AI provider is currently unavailable. Please try again later.",
            provider,
        )


    return ProviderRequestError(
        "An unexpected error occurred while communicating with the AI provider.",
        provider,
    )