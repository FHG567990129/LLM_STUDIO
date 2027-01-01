
import pytest

from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import Base, create_database_engine
from app.db.models import User, APIKey


@pytest.fixture
def test_engine(tmp_path):

    database_file = tmp_path / "test_database.db"

    engine = create_database_engine(
        f"sqlite:///{database_file.as_posix()}"
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    engine.dispose()


def test_database_tables_are_created(test_engine):

    inspector = inspect(test_engine)

    tables = inspector.get_table_names()

    assert "users" in tables
    assert "api_keys" in tables


def test_user_can_be_saved(test_engine):

    with Session(test_engine) as db:

        user = User(
            email="test@example.com",
            password_hash="test_hash",
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        assert user.id is not None
        assert user.email == "test@example.com"


def test_api_key_can_be_saved(test_engine):

    with Session(test_engine) as db:

        user = User(
            email="test@example.com",
            password_hash="test_hash",
        )

        db.add(user)
        db.commit()

        api_key = APIKey(
            user_id=user.id,
            provider="gemini",
            encrypted_key=b"test-encrypted-data",
        )

        db.add(api_key)
        db.commit()

        assert api_key.id is not None
        assert api_key.user_id == user.id


def test_duplicate_provider_key_is_rejected(test_engine):

    with Session(test_engine) as db:

        user = User(
            email="test@example.com",
            password_hash="test_hash",
        )

        db.add(user)
        db.commit()

        first_key = APIKey(
            user_id=user.id,
            provider="gemini",
            encrypted_key=b"encrypted-one",
        )

        second_key = APIKey(
            user_id=user.id,
            provider="gemini",
            encrypted_key=b"encrypted-two",
        )

        db.add(first_key)
        db.commit()

        db.add(second_key)

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()


def test_deleting_user_deletes_api_keys(test_engine):

    with Session(test_engine) as db:

        user = User(
            email="test@example.com",
            password_hash="test_hash",
        )

        db.add(user)
        db.commit()

        api_key = APIKey(
            user_id=user.id,
            provider="openai",
            encrypted_key=b"encrypted-test",
        )

        db.add(api_key)
        db.commit()

        db.delete(user)
        db.commit()

        remaining_keys = db.query(APIKey).filter_by(
            user_id=user.id
        ).all()

        assert len(remaining_keys) == 0
