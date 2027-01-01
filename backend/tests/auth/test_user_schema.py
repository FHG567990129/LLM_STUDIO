import pytest
from pydantic import ValidationError

from app.schemas.user import UserRegistration

def test_valid_registration_data():
    user = UserRegistration(
        email="test@example.com",
        password="SecurePass123",
    )

    assert user.email == "test@example.com"
    assert user.password == "SecurePass123"

def test_invalid_email():
    with pytest.raises(ValidationError):
        UserRegistration(
            email="invalid-email",
            password="SecurePass123",
        )

def test_password_too_short():
    with pytest.raises(ValidationError):
        UserRegistration(
            email="test@example.com",
            password="short",
        )
