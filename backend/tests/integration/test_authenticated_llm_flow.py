
from unittest.mock import patch, MagicMock

from app.db.models import APIKey, UsageLog
from app.core.encryption import decrypt_api_key


def register_and_login(client):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "integration-test@example.com",
            "password": "TestPassword123!",
        },
    )

    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "integration-test@example.com",
            "password": "TestPassword123!",
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_authenticated_gemini_llm_complete_flow(
    client,
    db_session,
):
    # STEP 1: Register and authenticate the user.
    headers = register_and_login(client)

    # STEP 2: Save the user's Gemini API key.
    test_api_key = "fake-gemini-api-key-for-testing"

    key_response = client.post(
        "/api/v1/api-keys/",
        headers=headers,
        json={
            "provider": "gemini",
            "api_key": test_api_key,
        },
    )

    assert key_response.status_code == 201

    key_data = key_response.json()

    assert key_data["provider"] == "gemini"
    assert "api_key" not in key_data
    assert "encrypted_key" not in key_data

    # STEP 3: Verify the API key is encrypted in the database.
    stored_key = (
        db_session.query(APIKey)
        .filter(APIKey.provider == "gemini")
        .first()
    )

    assert stored_key is not None
    assert isinstance(stored_key.encrypted_key, bytes)
    assert test_api_key.encode() not in stored_key.encrypted_key

    # STEP 4: Verify that the stored key can be decrypted.
    decrypted_key = decrypt_api_key(stored_key.encrypted_key)

    assert decrypted_key == test_api_key

    # STEP 5: Mock the external Gemini SDK response.
    mock_response = MagicMock()
    mock_response.text = "AI is artificial intelligence."

    mock_response.usage_metadata.prompt_token_count = 100
    mock_response.usage_metadata.candidates_token_count = 50
    mock_response.usage_metadata.total_token_count = 150

    with patch(
        "app.providers.gemini.genai.Client"
    ) as mock_client_class:

        mock_client = mock_client_class.return_value
        mock_client.models.generate_content.return_value = mock_response

        # STEP 6: Send an authenticated LLM request.
        llm_response = client.post(
            "/api/v1/llm/generate",
            headers=headers,
            json={
                "provider": "gemini",
                "prompt": "Explain artificial intelligence.",
            },
        )

        # STEP 7: Verify the Gemini SDK received the correct API key.
        mock_client_class.assert_called_once_with(
            api_key=test_api_key
        )

        mock_client.models.generate_content.assert_called_once()

        mock_client.close.assert_called_once()

    # STEP 8: Verify the generated response.
    assert llm_response.status_code == 200

    response_data = llm_response.json()

    assert response_data["provider"] == "gemini"
    assert response_data["content"] == (
        "AI is artificial intelligence."
    )
    assert response_data["input_tokens"] == 100
    assert response_data["output_tokens"] == 50
    assert response_data["total_tokens"] == 150

    # STEP 9: Verify usage tracking.
    usage = (
        db_session.query(UsageLog)
        .filter(UsageLog.provider == "gemini")
        .first()
    )

    assert usage is not None
    assert usage.model == response_data["model"]
    assert usage.input_tokens == 100
    assert usage.output_tokens == 50
    assert usage.total_tokens == 150
    assert usage.status == "success"

    # STEP 10: Verify usage belongs to the authenticated user.
    assert usage.user_id == stored_key.user_id


def test_users_cannot_access_each_others_api_keys(client):
    # Register and login User A.
    headers_a = register_and_login(client)

    # User A saves a Gemini API key.
    response_a = client.post(
        "/api/v1/api-keys/",
        headers=headers_a,
        json={
            "provider": "gemini",
            "api_key": "user-a-secret-key",
        },
    )

    assert response_a.status_code == 201

    # Register and login User B.
    registration_b = client.post(
        "/api/v1/auth/register",
        json={
            "email": "user-b@example.com",
            "password": "TestPassword123!",
        },
    )

    assert registration_b.status_code == 201

    login_b = client.post(
        "/api/v1/auth/login",
        json={
            "email": "user-b@example.com",
            "password": "TestPassword123!",
        },
    )

    assert login_b.status_code == 200

    headers_b = {
        "Authorization": f"Bearer {login_b.json()['access_token']}"
    }

    # User B lists their API keys.
    response_b = client.get(
        "/api/v1/api-keys/",
        headers=headers_b,
    )

    assert response_b.status_code == 200
    assert response_b.json() == []

    # User B cannot retrieve User A's Gemini key.
    response_b = client.get(
        "/api/v1/api-keys/gemini",
        headers=headers_b,
    )

    assert response_b.status_code == 404



def test_unauthenticated_users_cannot_access_protected_endpoints(client):
    # Attempt to save an API key without authentication.
    save_response = client.post(
        "/api/v1/api-keys/",
        json={
            "provider": "gemini",
            "api_key": "fake-secret-key",
        },
    )

    assert save_response.status_code == 401

    # Attempt to generate an LLM response without authentication.
    generate_response = client.post(
        "/api/v1/llm/generate",
        json={
            "provider": "gemini",
            "prompt": "Explain artificial intelligence.",
        },
    )

    assert generate_response.status_code == 401
