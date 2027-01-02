
from app.db.models import User, UsageLog
from app.services.usage_service import (
    record_usage,
    get_user_usage,
)


def create_test_user(db, email):
    user = User(
        email=email,
        password_hash="test_hash",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def test_record_successful_usage(db_session):
    user = create_test_user(db_session, "usage1@example.com")

    usage = record_usage(
        db=db_session,
        user_id=user.id,
        provider="gemini",
        model="gemini-2.5-flash",
        input_tokens=100,
        output_tokens=200,
        total_tokens=300,
        latency_ms=850.5,
        status="success",
    )

    assert usage.id is not None
    assert usage.user_id == user.id
    assert usage.provider == "gemini"
    assert usage.total_tokens == 300
    assert usage.status == "success"


def test_record_failed_usage(db_session):
    user = create_test_user(db_session, "usage2@example.com")

    usage = record_usage(
        db=db_session,
        user_id=user.id,
        provider="openai",
        model="gpt-4o-mini",
        status="failure",
        latency_ms=1200,
        error_type="ProviderRateLimitError",
    )

    assert usage.id is not None
    assert usage.status == "failure"
    assert usage.error_type == "ProviderRateLimitError"
    assert usage.total_tokens is None


def test_get_user_usage_returns_only_own_records(db_session):
    user1 = create_test_user(db_session, "usage3@example.com")
    user2 = create_test_user(db_session, "usage4@example.com")

    record_usage(
        db=db_session,
        user_id=user1.id,
        provider="gemini",
        model="gemini-2.5-flash",
        total_tokens=100,
        status="success",
    )

    record_usage(
        db=db_session,
        user_id=user2.id,
        provider="openai",
        model="gpt-4o-mini",
        total_tokens=200,
        status="success",
    )

    user1_records = get_user_usage(db_session, user1.id)

    assert len(user1_records) == 1
    assert user1_records[0].user_id == user1.id
    assert user1_records[0].total_tokens == 100


def test_get_user_usage_returns_empty_list(db_session):
    user = create_test_user(db_session, "usage5@example.com")

    records = get_user_usage(db_session, user.id)

    assert records == []
