
import pytest
from fastapi import status

from app.api.routes.llm import (
    PROVIDER_ERROR_STATUS_CODES,
)
from app.providers.exceptions import (
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderQuotaError,
    ProviderTimeoutError,
    ProviderModelError,
    ProviderUnavailableError,
    ProviderRequestError,
)


@pytest.mark.parametrize(
    "exception_class, expected_status",
    [
        (ProviderAuthenticationError, status.HTTP_502_BAD_GATEWAY),
        (ProviderRateLimitError, status.HTTP_429_TOO_MANY_REQUESTS),
        (ProviderQuotaError, status.HTTP_402_PAYMENT_REQUIRED),
        (ProviderTimeoutError, status.HTTP_504_GATEWAY_TIMEOUT),
        (ProviderModelError, status.HTTP_400_BAD_REQUEST),
        (ProviderUnavailableError, status.HTTP_503_SERVICE_UNAVAILABLE),
        (ProviderRequestError, status.HTTP_400_BAD_REQUEST),
    ],
)
def test_provider_exception_status_mapping(
    exception_class,
    expected_status,
):
    actual_status = PROVIDER_ERROR_STATUS_CODES[exception_class]
    assert actual_status == expected_status


def get_authenticated_headers(client):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "error-test@example.com",
            "password": "TestPassword123!",
        },
    )

    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "error-test@example.com",
            "password": "TestPassword123!",
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}



@pytest.mark.parametrize(
    "exception_class, expected_status",
    [
        (ProviderAuthenticationError, 502),
        (ProviderRateLimitError, 429),
        (ProviderQuotaError, 402),
        (ProviderTimeoutError, 504),
        (ProviderModelError, 400),
        (ProviderUnavailableError, 503),
        (ProviderRequestError, 400),
    ],
)
def test_llm_endpoint_handles_provider_errors(
    client,
    monkeypatch,
    exception_class,
    expected_status,
):
    from app.api.routes import llm

    headers = get_authenticated_headers(client)

    def raise_provider_error(**kwargs):
        raise exception_class(
            "SECRET_INTERNAL_PROVIDER_DETAILS",
            "gemini",
        )

    monkeypatch.setattr(
        llm,
        "generate_user_llm_response",
        raise_provider_error,
    )

    response = client.post(
        "/api/v1/llm/generate",
        headers=headers,
        json={
            "provider": "gemini",
            "prompt": "Explain AI",
        },
    )

    assert response.status_code == expected_status

    
    assert "SECRET_INTERNAL_PROVIDER_DETAILS" not in response.text
