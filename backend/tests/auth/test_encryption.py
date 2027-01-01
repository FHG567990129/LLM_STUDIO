import base64
import secrets

import pytest

from app.core import encryption
from app.core.encryption import encrypt_api_key, decrypt_api_key

def generate_test_key():
    return base64.urlsafe_b64encode(
        secrets.token_bytes(32)
    ).decode("utf-8")

@pytest.fixture
def test_encryption_key(monkeypatch):
    key = generate_test_key()

    monkeypatch.setattr(
        encryption.settings,
        "api_key_encryption_key",
        key,
    )
    return key

def test_encrypt_and_decrypt_api_key(test_encryption_key):
    original_key = "test-gemini-api-key-123"

    encrypted = encrypt_api_key(original_key)
    decrypted = decrypt_api_key(encrypted)

    assert decrypted == original_key

def test_encrypted_data_does_not_contain_plaintext(test_encryption_key):
    original_key = "test-secret-api-key"

    encrypted = encrypt_api_key(original_key)

    assert original_key.encode("utf-8") not in encrypted


def test_encryption_uses_different_nonce_each_time(test_encryption_key):
    original_key = "test-api-key"

    encrypted_one = encrypt_api_key(original_key)
    encrypted_two = encrypt_api_key(original_key)

    assert encrypted_one != encrypted_two

def test_decryption_fails_with_wrong_key(test_encryption_key, monkeypatch):
    encrypted = encrypt_api_key("test-api-key")

    wrong_key = generate_test_key()

    monkeypatch.setattr(
        encryption.settings,
        "api_key_encryption_key",
        wrong_key,
    )

    with pytest.raises(ValueError, match="decryption failed"):
        decrypt_api_key(encrypted)

def test_decryption_fails_when_data_is_tampered(test_encryption_key):
    encrypted = encrypt_api_key("test-api-key")

    tampered = bytearray(encrypted)
    tampered[-1] ^= 1

    with pytest.raises(ValueError, match="decryption failed"):
        decrypt_api_key(bytes(tampered))        


def test_empty_api_key_cannot_be_encrypted(test_encryption_key):
    with pytest.raises(ValueError, match="cannot be empty"):
        encrypt_api_key("")

def test_invalid_encrypted_data_is_rejected(test_encryption_key):
    with pytest.raises(ValueError, match="Invalid encrypted"):
        decrypt_api_key(b"too-short")

def test_invalid_encryption_key_length_is_rejected(monkeypatch):
    invalid_key = base64.urlsafe_b64encode(b"short-key").decode("utf-8")

    monkeypatch.setattr(
        encryption.settings,
        "api_key_encryption_key",
        invalid_key,
    )

    with pytest.raises(ValueError, match="exactly 32 bytes"):
        encrypt_api_key("test-api-key")

