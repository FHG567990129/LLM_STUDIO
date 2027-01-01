from datetime import timedelta

import pytest

from app.core.jwt import create_access_token, decode_access_token

def test_create_access_token():
    token = create_access_token("1")

    assert isinstance(token, str)
    assert len(token) > 0

def test_decode_access_token():
    token = create_access_token("123")

    payload = decode_access_token(token)

    assert payload["sub"] == "123"
    assert "exp" in payload
    assert "iat" in payload

def test_invalid_token():
    with pytest.raises(ValueError):
        decode_access_token("invalid.token.value")

def test_expired_token():
    token = create_access_token(
        "123",
        expires_delta=timedelta(seconds=-1)
    )

    with pytest.raises(ValueError):
        decode_access_token(token)            
