def test_login_success(client):
    registration_data = {
        "email": "login@example.com",
        "password": "SecurePass123"
    }

    client.post(
        "/api/v1/auth/register",
        json=registration_data
    )

    response = client.post(
        "/api/v1/auth/login",
        json=registration_data
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    registration_data = {
        "email": "login@example.com",
        "password": "SecurePass123"
    }

    client.post(
        "/api/v1/auth/register",
        json=registration_data
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "login@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"