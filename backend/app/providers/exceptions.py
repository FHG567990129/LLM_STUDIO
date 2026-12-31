
class ProviderError(Exception):
    """Base exception for all LLM provider errors."""

    def __init__(
        self,
        message: str,
        provider: str,
    ):
        self.message = message
        self.provider = provider

        super().__init__(message)


class ProviderAuthenticationError(ProviderError):
    """Invalid or unauthorized API key."""


class ProviderRateLimitError(ProviderError):
    """Provider rate limit exceeded."""


class ProviderQuotaError(ProviderError):
    """Provider usage quota or billing limit exceeded."""


class ProviderTimeoutError(ProviderError):
    """Provider request timed out."""


class ProviderModelError(ProviderError):
    """Requested model is unavailable or unsupported."""


class ProviderUnavailableError(ProviderError):
    """Provider service is temporarily unavailable."""


class ProviderRequestError(ProviderError):
    """Invalid request sent to the provider."""
