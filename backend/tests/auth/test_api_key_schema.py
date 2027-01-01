import pytest
from pydantic import ValidationError

from app.schemas.api_key import APIKeyCreate, APIKeyResponse

def test_valid_api_key_request():
    data = APIKeyCreate(
        provider="gemini",
        api_key="test-secret-key",
    )

    assert data.provider == "gemini"
    assert data.api_key == "test-secret-key"

def test_invalid_provider_is_rejected():
    with pytest.raises(ValidationError):
        APIKeyCreate(
            provider="invalid-provider",
            api_key="test-secret-key",
        )

def test_empty_api_key_is_rejected():
    with pytest.raises(ValidationError):
        APIKeyCreate(
            provider="openai",
            api_key="",
        )

def test_api_key_response_does_not_expose_secrets():
    response = APIKeyResponse(
        id=1,
        provider="gemini",
        created_at="2027-01-01T10:00:00",
        updated_at="2027-01-01T10:00:00",
    )

    response_data = response.model_dump()

    assert "api_key" not in response_data
    assert "encrypted_key" not in response_data
    assert "user_id" not in response_data        