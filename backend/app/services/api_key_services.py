from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.encryption import encrypt_api_key, decrypt_api_key
from app.db.models import APIKey

SUPPORTED_PROVIDERS = {
    "openai",
    "gemini",
    "anthropic",
    "groq",
}

def save_api_key(
    db: Session,
    user_id: int,
    provider: str,
    api_key: str,
):
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError("Unsupported provider.")

    if not api_key:
        raise ValueError("API key cannot be empty.")

    encrypted_key = encrypt_api_key(api_key)

    existing_key = db.scalar(
        select(APIKey).where(
            APIKey.user_id == user_id,
            APIKey.provider == provider,
        )
    )

    if existing_key:
        existing_key.encrypted_key = encrypted_key
        existing_key.key_version = "v1"
        db.commit()
        db.refresh(existing_key)
        return existing_key
    
    new_api_key = APIKey(
        user_id=user_id,
        provider=provider,
        encrypted_key=encrypted_key,
        key_version="v1",
    )

    db.add(new_api_key)
    db.commit()
    db.refresh(new_api_key)

    return new_api_key

def get_decrypted_api_key(
    db: Session,
    user_id: int,
    provider: str,
) -> str | None:
    stored_key = db.scalar(
        select(APIKey).where(
            APIKey.user_id == user_id,
            APIKey.provider == provider,
        )
    )

    if stored_key is None:
        return None

    return decrypt_api_key(stored_key.encrypted_key)

def list_user_api_keys(
    db: Session,
    user_id: int,
) -> list[APIKey]:
    return list(
        db.scalars(
            select(APIKey).where(APIKey.user_id == user_id)
        ).all()
    )

def delete_api_key(
    db: Session,
    user_id: int,
    provider: str,
) -> bool:
    stored_key = db.scalar(
        select(APIKey).where(
            APIKey.user_id == user_id,
            APIKey.provider == provider,
        )
    )

    if stored_key is None:
        return False

    db.delete(stored_key)
    db.commit()

    return True
    