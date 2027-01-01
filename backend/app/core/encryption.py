import base64
import binascii
import secrets

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.config import settings

NONCE_SIZE = 12
KEY_SIZE = 32

def _get_encryption_key():
    try:
        key = base64.urlsafe_b64decode(
            settings.api_key_encryption_key
        )
    except (ValueError, binascii.Error):
        raise ValueError("Invalid API key encryption configuration.") from None

    if len(key) != KEY_SIZE:
        raise ValueError("Encryption key must be exactly 32 bytes.")

    return key

def encrypt_api_key(api_key: str):
    if not api_key:
        raise ValueError("API key cannot be empty.")

    key = _get_encryption_key()

    nonce = secrets.token_bytes(NONCE_SIZE)
    aesgcm = AESGCM(key)

    ciphertext = aesgcm.encrypt(
        nonce,
        api_key.encode("utf-8"),
        None,
    )

    return nonce + ciphertext

def decrypt_api_key(encrypted_data: bytes):
    if not encrypted_data or len(encrypted_data) < NONCE_SIZE + 16:
        raise ValueError("Invalid encrypted API key data.")

    key = _get_encryption_key()


    nonce = encrypted_data[:NONCE_SIZE]
    ciphertext = encrypted_data[NONCE_SIZE:]

    aesgcm = AESGCM(key)

    try:
        plaintext = aesgcm.decrypt(
            nonce,
            ciphertext,
            None,
        )
    except InvalidTag:
       raise ValueError("API key decryption failed.") from None

    return plaintext.decode("utf-8") 