from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.utils.passwords import hash_password


class DuplicateEmailError(Exception):
    """Raised when an account already uses the requested email address."""


def create_user(db: Session, request: RegisterRequest) -> User:
    user = User(
        full_name=request.full_name,
        email=request.email,
        phone_number=request.phone_number,
        hashed_password=hash_password(request.password.get_secret_value()),
        preferred_language=request.preferred_language,
    )
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as exc:
        db.rollback()
        if db.scalar(select(User.id).where(User.email == request.email)) is not None:
            raise DuplicateEmailError from exc
        raise


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))
