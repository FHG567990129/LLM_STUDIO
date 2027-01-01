import base64
import secrets

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import encryption
from app.db.database import Base
from app.db.models import User, APIKey

from app.services.api_key_services import (
    save_api_key,
    get_decrypted_api_key,
    list_user_api_keys,
    delete_api_key,
)

@pytest.fixture
def db_session(monkeypatch):
    test_key = base64.urlsafe_b64encode(
        secrets.token_bytes(32)
    ).decode("utf-8")

    monkeypatch.setattr(
        encryption.settings,
        "api_key_encryption_key",
        test_key,
    )

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    db = TestingSession()

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

@pytest.fixture
def two_users(db_session):
    user_a = User(
        email="usera@example.com",
        password_hash="test-hash-a",
    )

    user_b = User(
        email="userb@example.com",
        password_hash="test-hash-b",
    )

    db_session.add_all([user_a, user_b])
    db_session.commit()

    db_session.refresh(user_a)
    db_session.refresh(user_b)

    return user_a, user_b   

def test_save_api_key_encrypts_before_storage(db_session, two_users):
    user_a, _ = two_users

    original_key = "test-gemini-secret"

    saved = save_api_key(
        db_session,
        user_a.id,
        "gemini",
        original_key,
    )

    assert saved.user_id == user_a.id
    assert saved.provider == "gemini"
    assert saved.encrypted_key != original_key.encode()
    assert original_key.encode() not in saved.encrypted_key   

def test_retrieve_decrypts_correct_api_key(db_session, two_users):
    user_a, _ = two_users

    save_api_key(
        db_session,
        user_a.id,
        "openai",
        "test-openai-secret",
    )

    result = get_decrypted_api_key(
        db_session,
        user_a.id,
        "openai",
    )

    assert result == "test-openai-secret"    


def test_users_cannot_access_each_others_keys(db_session, two_users):
    user_a, user_b = two_users

    save_api_key(
        db_session,
        user_a.id,
        "gemini",
        "user-a-secret",
    )

    result = get_decrypted_api_key(
        db_session,
        user_b.id,
        "gemini",
    )

    assert result is None

def test_user_can_only_list_own_api_keys(db_session, two_users):
    user_a, user_b = two_users

    save_api_key(
        db_session,
        user_a.id,
        "openai",
        "user-a-secret",
    )

    save_api_key(
        db_session,
        user_b.id,
        "gemini",
        "user-b-secret",
    )

    user_a_keys = list_user_api_keys(db_session, user_a.id)

    assert len(user_a_keys) == 1
    assert user_a_keys[0].provider == "openai"
    assert user_a_keys[0].user_id == user_a.id

def test_saving_same_provider_updates_existing_key(db_session, two_users):
    user_a, _ = two_users

    save_api_key(
        db_session,
        user_a.id,
        "gemini",
        "old-secret",
    )

    save_api_key(
        db_session,
        user_a.id,
        "gemini",
        "new-secret",
    )

    keys = list_user_api_keys(db_session, user_a.id)

    assert len(keys) == 1

    decrypted = get_decrypted_api_key(
        db_session,
        user_a.id,
        "gemini",
    )

    assert decrypted == "new-secret"

def test_delete_api_key_only_deletes_owners_key(db_session, two_users):
    user_a, user_b = two_users

    save_api_key(
        db_session,
        user_a.id,
        "groq",
        "user-a-secret",
    )

    deleted = delete_api_key(
        db_session,
        user_b.id,
        "groq",
    )

    assert deleted is False

    remaining = get_decrypted_api_key(
        db_session,
        user_a.id,
        "groq",
    )

    assert remaining == "user-a-secret"


def test_delete_own_api_key(db_session, two_users):
    user_a, _ = two_users

    save_api_key(
        db_session,
        user_a.id,
        "anthropic",
        "test-secret",
    )

    deleted = delete_api_key(
        db_session,
        user_a.id,
        "anthropic",
    )

    assert deleted is True

    result = get_decrypted_api_key(
        db_session,
        user_a.id,
        "anthropic",
    )

    assert result is None


def test_unsupported_provider_is_rejected(db_session, two_users):
    user_a, _ = two_users

    with pytest.raises(ValueError, match="Unsupported provider"):
        save_api_key(
            db_session,
            user_a.id,
            "unsupported",
            "test-secret",
        )

