
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.db.models import User, APIKey
from app.schemas.user import UserRegistration
from app.services.auth_services import (
    register_user,
    authenticate_user,
    EmailAlreadyRegisteredError,
)
from app.core.security import verify_password

from app.services.auth_services import authenticate_user, register_user
from app.schemas.user import UserRegistration


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )

    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_register_user_success(db_session):
    user_data = UserRegistration(
        email="test@example.com",
        password="SecurePass123",
    )

    user = register_user(
        db=db_session,
        user_data=user_data,
    )

    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.password_hash != "SecurePass123"

    assert verify_password(
        "SecurePass123",
        user.password_hash,
    )


def test_register_user_normalizes_email(db_session):
    user_data = UserRegistration(
        email="TEST@example.com",
        password="SecurePass123",
    )

    user = register_user(
        db=db_session,
        user_data=user_data,
    )

    assert user.email == "test@example.com"
    assert verify_password(
        "SecurePass123",
        user.password_hash,
    )


def test_duplicate_email_is_rejected(db_session):
    user_data = UserRegistration(
        email="test@example.com",
        password="SecurePass123",
    )

    register_user(
        db=db_session,
        user_data=user_data,
    )

    with pytest.raises(EmailAlreadyRegisteredError):
        register_user(
            db=db_session,
            user_data=user_data,
        )


def test_authenticate_user_success(db_session):
    user_data = UserRegistration(
        email="login@example.com",
        password="SecurePass123"
    )

    register_user(db_session, user_data)

    user = authenticate_user(
        db_session,
        "LOGIN@example.com",
        "SecurePass123"
    )

    assert user is not None
    assert user.email == "login@example.com"


def test_authenticate_user_wrong_password(db_session):
    user_data = UserRegistration(
        email="login@example.com",
        password="SecurePass123"
    )

    register_user(db_session, user_data)

    user = authenticate_user(
        db_session,
        "login@example.com",
        "WrongPassword123"
    )

    assert user is None