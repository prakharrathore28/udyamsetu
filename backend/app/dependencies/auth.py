from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.user import User
from app.models.auth_session import AuthSession
from app.utils.tokens import AccessTokenClaims, TokenConfigurationError, decode_access_token
from app.services.auth_sessions import SESSION_IDLE_AGE_SECONDS

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        claims = decode_access_token(token)
    except TokenConfigurationError as exc:
        raise HTTPException(status_code=503, detail="Authentication is unavailable") from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    try:
        now = datetime.now(UTC)
        session_active = db.scalar(select(exists().where(
            AuthSession.session_id == claims.session_id,
            AuthSession.user_id == claims.user_id,
            AuthSession.revoked_at.is_(None),
            AuthSession.consumed_at.is_(None),
            AuthSession.expires_at > now,
            AuthSession.created_at > now - timedelta(seconds=SESSION_IDLE_AGE_SECONDS),
        )))
        user = db.get(User, claims.user_id) if session_active else None
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="User service is unavailable") from exc
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Inactive account")
    return user


def get_optional_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    if token is None:
        return None
    return get_current_user(token, db)




CurrentUser = Annotated[User, Depends(get_current_user)]
OptionalCurrentUser = Annotated[User | None, Depends(get_optional_current_user)]
