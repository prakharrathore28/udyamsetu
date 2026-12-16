"""Refresh-token lifecycle and browser cookie helpers."""

import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from hmac import compare_digest

from fastapi import HTTPException, Request, Response, status
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.models.auth_session import AuthSession

REFRESH_COOKIE = "udyam_refresh"
CSRF_COOKIE = "udyam_csrf"
SESSION_MAX_AGE_SECONDS = 30 * 24 * 60 * 60
SESSION_IDLE_AGE_SECONDS = 7 * 24 * 60 * 60
CONCURRENT_REFRESH_GRACE_SECONDS = 5
COOKIE_PATH = "/api/v1/auth"


def opaque_token() -> str:
    return secrets.token_urlsafe(48)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def new_refresh_row(user_id: uuid.UUID, session_id: uuid.UUID, token: str, expires_at: datetime) -> AuthSession:
    return AuthSession(
        session_id=session_id,
        user_id=user_id,
        token_hash=token_hash(token),
        expires_at=expires_at,
    )


def settings_for(request: Request) -> Settings:
    return getattr(request.app.state, "settings", None) or get_settings()


def validate_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    allowed = settings_for(request).cors_origins
    if not origin or origin not in allowed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Request origin is not allowed")


def validate_csrf(request: Request) -> None:
    cookie_value = request.cookies.get(CSRF_COOKIE, "")
    header_value = request.headers.get("X-CSRF-Token", "")
    if not cookie_value or not header_value or not compare_digest(cookie_value, header_value):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF validation failed")


def set_auth_cookies(response: Response, refresh: str, csrf: str, expires_at: datetime) -> None:
    max_age = max(0, int((expires_at - datetime.now(UTC)).total_seconds()))
    response.set_cookie(
        REFRESH_COOKIE, refresh, max_age=max_age, httponly=True, secure=True,
        samesite="lax", path=COOKIE_PATH,
    )
    response.set_cookie(
        CSRF_COOKIE, csrf, max_age=max_age, httponly=False, secure=True,
        samesite="lax", path="/",
    )


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(REFRESH_COOKIE, path=COOKIE_PATH, secure=True, httponly=True, samesite="lax")
    response.delete_cookie(CSRF_COOKIE, path="/", secure=True, httponly=False, samesite="lax")


def revoke_session(db: Session, session_id: uuid.UUID, reason: str, now: datetime | None = None) -> None:
    db.execute(
        update(AuthSession)
        .where(AuthSession.session_id == session_id, AuthSession.revoked_at.is_(None))
        .values(revoked_at=now or datetime.now(UTC), revocation_reason=reason)
    )


def revoke_user_sessions(db: Session, user_id: uuid.UUID, reason: str, now: datetime | None = None) -> None:
    db.execute(
        update(AuthSession)
        .where(AuthSession.user_id == user_id, AuthSession.revoked_at.is_(None))
        .values(revoked_at=now or datetime.now(UTC), revocation_reason=reason)
    )


def utc_datetime(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
