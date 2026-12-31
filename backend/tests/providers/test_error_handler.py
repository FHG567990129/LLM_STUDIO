import pytest

from app.providers.error_handler import normalize_provider_error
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

class MockAPIError(Exception):
    def __init__(self, status_code, message="Mock API error"):
        self.status_code = status_code
        super().__init__(message)

@pytest.mark.parametrize(
    "status_code, expected_exception",
    [
        (401, ProviderAuthenticationError),
        (403, ProviderAuthenticationError),
        (429, ProviderRateLimitError),
        (404, ProviderModelError),
        (408, ProviderTimeoutError),
        (500, ProviderUnavailableError),
        (503, ProviderUnavailableError),
        (400, ProviderRequestError),
    ],
)

def test_http_errors_are_normalized(
    status_code,
    expected_exception,
):
    original_error = MockAPIError(status_code)

    result = normalize_provider_error(
        original_error,
        "gemini",
    )

    assert isinstance(result, expected_exception)
    assert result.provider == "gemini"
    assert isinstance(result, ProviderError)

def test_quota_error_is_detected():
    error = MockAPIError(
        429,
        "insufficient_quota",
    )

    result = normalize_provider_error(error, "openai")

    assert isinstance(result, ProviderQuotaError)
    assert result.provider == "openai"

def test_timeout_error_is_detected():
    error = TimeoutError("Request timed out")

    result = normalize_provider_error(error, "anthropic")

    assert isinstance(result, ProviderTimeoutError)

def test_existing_provider_error_is_preserved():
    original = ProviderAuthenticationError(
        "Authentication failed.",
        "groq",
    ) 

    result = normalize_provider_error(
        original,
        "groq",
    )

    assert result is original


def test_unknown_error_uses_safe_message():
    error = Exception(
        "Internal error. API key: SECRET_TEST_KEY"
    )

    result = normalize_provider_error(error, "gemini")

    assert isinstance(result, ProviderRequestError)
    assert "SECRET_TEST_KEY" not in result.message


def test_error_does_not_expose_raw_exception():
    error = MockAPIError(
        401,
        "Invalid key: SECRET_TEST_KEY",
    )

    result = normalize_provider_error(error, "openai")

    assert isinstance(result, ProviderAuthenticationError)
    assert "SECRET_TEST_KEY" not in result.message
    assert result.message == (
        "Provider authentication failed. "
        "Check your API key and permissions."
    )
       