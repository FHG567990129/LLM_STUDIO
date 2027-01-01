
from datetime import timedelta

from app.core.jwt import create_access_token
from app.db.models import User
from app.core.security import hash_password

from app.core.jwt import create_access_token
from app.db.models import User
from app.core.security import hash_password

from app.main import app

def test_protected_endpoint_with_valid_token(client):
    registration = {
        "email": "protected@example.com",
        "password": "SecurePass123",
    }

    client.post(
        "/api/v1/auth/register",
        json=registration,
    )

    login = client.post(
        "/api/v1/auth/login",
        json=registration,
    )

    token = login.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "protected@example.com"
    assert "password_hash" not in response.json()


def test_protected_endpoint_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_protected_endpoint_with_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401

def test_protected_endpoint_with_expired_token(client):
    token = create_access_token(
        subject="1",
        expires_delta=timedelta(seconds=-1),
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401

def test_inactive_user_cannot_access_protected_endpoint(client):
    registration = {
        "email": "inactive@example.com",
        "password": "SecurePass123",
    }

    client.post(
        "/api/v1/auth/register",
        json=registration,
    )

    # Retrieve the test database session through the app dependency.
    from app.db.database import get_db

    db_generator = app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        user = db.query(User).filter(
            User.email == "inactive@example.com"
        ).first()

        user.is_active = False
        db.commit()

        token = create_access_token(subject=str(user.id))
    finally:
        db_generator.close()

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


