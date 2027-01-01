from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.models import User
from app.schemas.user import UserRegistration

from app.core.security import verify_password

class EmailAlreadyRegisteredError(Exception):
    """Raised when an email address is already registered."""

def register_user(
    db: Session,
    user_data: UserRegistration,
) -> User:
    normalized_email = str(user_data.email).strip().lower()
    existing_user = db.scalar(
        select(User).where(User.email == normalized_email)
    )

    if existing_user:
        raise EmailAlreadyRegisteredError(
            "An account with this email already exists."
        )

    hashed_password = hash_password(user_data.password)

    new_user = User(
        email=normalized_email,
        password_hash=hashed_password,
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise EmailAlreadyRegisteredError(
            "An account with this email already exists."
        ) from None

    return new_user

def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    normalized_email = email.strip().lower()

    user = db.scalar(
        select(User).where(User.email == normalized_email)
    )

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user




