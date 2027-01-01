def register_and_login(client, email, password="TestPassword123!"):
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert register_response.status_code in (200, 201)

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }

def test_api_key_endpoints_require_authentication(client):
    response = client.get("/api/v1/api-keys/")

    assert response.status_code == 401


def test_user_can_save_api_key(client):
    headers = register_and_login(
        client,
        "user1@example.com",
    )

    response = client.post(
        "/api/v1/api-keys/",
        headers=headers,
        json={
            "provider": "gemini",
            "api_key": "test-gemini-secret",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["provider"] == "gemini"
    assert "encrypted_key" not in data
    assert "api_key" not in data
    assert "user_id" not in data


def test_user_can_list_own_api_keys(client):
    headers = register_and_login(
        client,
        "user2@example.com",
    )

    client.post(
        "/api/v1/api-keys/",
        headers=headers,
        json={
            "provider": "openai",
            "api_key": "test-openai-secret",
        },
    )

    response = client.get(
        "/api/v1/api-keys/",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["provider"] == "openai"
    assert "encrypted_key" not in data[0]
    assert "api_key" not in data[0]


def test_user_cannot_access_another_users_api_key(client):
    user_a_headers = register_and_login(
        client,
        "usera@example.com",
    )

    user_b_headers = register_and_login(
        client,
        "userb@example.com",
    )

    # User A saves a Gemini API key.
    save_response = client.post(
        "/api/v1/api-keys/",
        headers=user_a_headers,
        json={
            "provider": "gemini",
            "api_key": "user-a-secret",
        },
    )

    assert save_response.status_code == 201

    # User B attempts to access User A's provider key.
    response = client.get(
        "/api/v1/api-keys/gemini",
        headers=user_b_headers,
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_api_key(client):
    user_a_headers = register_and_login(
        client,
        "deletea@example.com",
    )

    user_b_headers = register_and_login(
        client,
        "deleteb@example.com",
    )

    client.post(
        "/api/v1/api-keys/",
        headers=user_a_headers,
        json={
            "provider": "groq",
            "api_key": "user-a-groq-secret",
        },
    )

    # User B attempts deletion.
    response = client.delete(
        "/api/v1/api-keys/groq",
        headers=user_b_headers,
    )

    assert response.status_code == 404

    # User A's key must still exist.
    owner_response = client.get(
        "/api/v1/api-keys/groq",
        headers=user_a_headers,
    )

    assert owner_response.status_code == 200


def test_user_can_delete_own_api_key(client):
    headers = register_and_login(
        client,
        "deleteown@example.com",
    )

    client.post(
        "/api/v1/api-keys/",
        headers=headers,
        json={
            "provider": "anthropic",
            "api_key": "test-anthropic-secret",
        },
    )

    response = client.delete(
        "/api/v1/api-keys/anthropic",
        headers=headers,
    )

    assert response.status_code == 200

    # Confirm the key no longer exists.
    get_response = client.get(
        "/api/v1/api-keys/anthropic",
        headers=headers,
    )

    assert get_response.status_code == 404


def test_invalid_provider_is_rejected(client):
    headers = register_and_login(
        client,
        "invalidprovider@example.com",
    )

    response = client.post(
        "/api/v1/api-keys/",
        headers=headers,
        json={
            "provider": "invalid-provider",
            "api_key": "test-secret",
        },
    )

    assert response.status_code == 422


def test_user_cannot_save_api_key_without_token(client):
    response = client.post(
        "/api/v1/api-keys/",
        json={
            "provider": "gemini",
            "api_key": "test-secret",
        },
    )

    assert response.status_code == 401