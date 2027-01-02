
from unittest.mock import patch

from app.db.models import UsageLog
from app.providers.exceptions import ProviderRateLimitError
from app.schemas.llm_response import LLMResponse


def get_authenticated_headers(client):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "usage-test@example.com",
            "password": "TestPassword123!",
        },
    )

    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "usage-test@example.com",
            "password": "TestPassword123!",
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_successful_llm_request_records_usage(client, db_session):
    headers = get_authenticated_headers(client)

    with patch(
        "app.api.routes.llm.generate_user_llm_response"
    ) as mock_generate:

        mock_generate.return_value = LLMResponse(
            provider="gemini",
            model="gemini-2.5-flash",
            content="AI is artificial intelligence.",
            input_tokens=100,
            output_tokens=50,
            total_tokens=150,
            latency_ms=500.0,
        )

        response = client.post(
            "/api/v1/llm/generate",
            headers=headers,
            json={
                "provider": "gemini",
                "prompt": "Explain AI",
            },
        )

    assert response.status_code == 200
    assert response.json()["total_tokens"] == 150

    usage = db_session.query(UsageLog).first()

    assert usage is not None
    assert usage.provider == "gemini"
    assert usage.model == "gemini-2.5-flash"
    assert usage.input_tokens == 100
    assert usage.output_tokens == 50
    assert usage.total_tokens == 150
    assert usage.status == "success"
    assert usage.error_type is None


def test_failed_llm_request_records_usage(client, db_session):
    headers = get_authenticated_headers(client)

    with patch(
        "app.api.routes.llm.generate_user_llm_response"
    ) as mock_generate:

        mock_generate.side_effect = ProviderRateLimitError(
            "Rate limit exceeded",
            "gemini",
        )

        response = client.post(
            "/api/v1/llm/generate",
            headers=headers,
            json={
                "provider": "gemini",
                "prompt": "Explain AI",
            },
        )

    assert response.status_code == 429

    usage = db_session.query(UsageLog).first()

    assert usage is not None
    assert usage.provider == "gemini"
    assert usage.status == "failure"
    assert usage.error_type == "ProviderRateLimitError"


def test_llm_response_survives_usage_logging_failure(client):
    headers = get_authenticated_headers(client)

    with patch(
        "app.api.routes.llm.generate_user_llm_response"
    ) as mock_generate:

        mock_generate.return_value = LLMResponse(
                    provider="gemini",
                    model="gemini-2.5-flash",
                    content="AI is artificial intelligence.",
                    input_tokens=100,
                    output_tokens=50,
                    total_tokens=150,
                    latency_ms=500.0,
                )

        with patch(
            "app.api.routes.llm.record_usage",
            side_effect=RuntimeError("Database unavailable"),
        ):
            response = client.post(
                "/api/v1/llm/generate",
                headers=headers,
                json={
                    "provider": "gemini",
                    "prompt": "Explain AI",
                },
            )

    assert response.status_code == 200
    assert response.json()["content"] == (
        "AI is artificial intelligence."
    )
