import logging
import secrets
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import TypeAdapter, ValidationError
from pydantic.networks import EmailStr
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.auth import PasswordChangeRequest, RegisterRequest, TokenResponse
from app.schemas.common import APIResponse
from app.schemas.user import MessageResponse, UserPublic
from app.services.auth_service import DuplicateEmailError, create_user, get_user_by_email
from app.utils.passwords import hash_password, verify_password
from app.utils.tokens import TokenConfigurationError, create_access_token
from app.dependencies.auth import CurrentUser
from app.models.user import User
from app.models.auth_session import AuthSession
from app.dependencies.auth_limits import enforce_login_rate_limit
from app.services.auth_sessions import (
    CONCURRENT_REFRESH_GRACE_SECONDS,
    COOKIE_PATH,
    CSRF_COOKIE,
    REFRESH_COOKIE,
    SESSION_IDLE_AGE_SECONDS,
    SESSION_MAX_AGE_SECONDS,
    clear_auth_cookies,
    new_refresh_row,
    opaque_token,
    revoke_session,
    revoke_user_sessions,
    set_auth_cookies,
    settings_for,
    token_hash,
    utc_datetime,
    validate_csrf,
    validate_origin,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["authentication"])


def invalid_refresh_response(detail: str) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"success": False, "error": {"code": "HTTP_ERROR", "message": detail}},
        headers={"Cache-Control": "no-store"},
    )
    clear_auth_cookies(response)
    return response


@router.post(
    "/register",
    response_model=APIResponse[UserPublic],
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"description": "An account with this email already exists"},
        503: {"description": "Registration service is unavailable"},
    },
    summary="Create a user account",
)
def register(request: RegisterRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        user = create_user(db, request)
    except DuplicateEmailError:
        raise HTTPException(status_code=409, detail="An account with this email already exists") from None
    except SQLAlchemyError as exc:
        logger.error("Registration database operation failed")
        raise HTTPException(status_code=503, detail="Registration is temporarily unavailable") from exc
    return {"success": True, "data": user}


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={
        401: {"description": "Email or password is incorrect"},
        503: {"description": "Authentication service is unavailable"},
    },
    summary="Exchange email and password for a bearer token",
    description="OAuth2 password flow. Submit the account email in the `username` form field.",
)
def login(
    request: Request,
    response: Response,
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> TokenResponse:
    enforce_login_rate_limit(request)
    origin = request.headers.get("origin")
    if origin and origin not in settings_for(request).cors_origins:
        raise HTTPException(status_code=403, detail="Request origin is not allowed")
    try:
        email = str(TypeAdapter(EmailStr).validate_python(form.username.strip())).lower()
    except ValidationError:
        email = ""
    try:
        user = get_user_by_email(db, email) if email else None
    except SQLAlchemyError as exc:
        logger.error("Login database lookup failed")
        raise HTTPException(status_code=503, detail="Authentication is temporarily unavailable") from exc
    if user is None or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    now = datetime.now(UTC)
    session_id = uuid.uuid4()
    refresh_token = opaque_token()
    csrf_token = opaque_token()
    expires_at = now + timedelta(seconds=SESSION_MAX_AGE_SECONDS)
    refresh_row = new_refresh_row(user.id, session_id, refresh_token, expires_at)
    try:
        token, expires_in = create_access_token(user.id, session_id)
        db.add(refresh_row)
        db.commit()
    except TokenConfigurationError as exc:
        raise HTTPException(status_code=503, detail="Authentication is not configured") from exc
    except jwt.PyJWTError as exc:
        logger.error("Access token generation failed")
        raise HTTPException(status_code=503, detail="Authentication is temporarily unavailable") from exc
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    set_auth_cookies(response, refresh_token, csrf_token, expires_at)
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    responses={401: {"description": "Refresh session is invalid or expired"}, 403: {"description": "Origin or CSRF validation failed"}},
    summary="Rotate the current refresh token",
)
def refresh_session(request: Request, response: Response, db: Session = Depends(get_db)) -> TokenResponse | JSONResponse:
    validate_origin(request)
    validate_csrf(request)
    presented = request.cookies.get(REFRESH_COOKIE)
    if not presented:
        return invalid_refresh_response("Refresh session is invalid or expired")
    now = datetime.now(UTC)
    try:
        current = db.scalar(select(AuthSession).where(AuthSession.token_hash == token_hash(presented)).with_for_update())
        if current is None or current.revoked_at is not None:
            return invalid_refresh_response("Refresh session is invalid or expired")
        expiry = utc_datetime(current.expires_at)
        idle_cutoff = now - timedelta(seconds=SESSION_IDLE_AGE_SECONDS)
        if expiry <= now or utc_datetime(current.created_at) <= idle_cutoff:
            revoke_session(db, current.session_id, "expired", now)
            db.commit()
            return invalid_refresh_response("Refresh session is invalid or expired")
        if current.consumed_at is not None:
            consumed_at = utc_datetime(current.consumed_at)
            elapsed = (now - consumed_at).total_seconds()
            if (CONCURRENT_REFRESH_GRACE_SECONDS > 0 and 0 <= elapsed <= CONCURRENT_REFRESH_GRACE_SECONDS):
                raise HTTPException(status_code=409, detail="A refresh is already in progress; retry shortly")
            revoke_session(db, current.session_id, "refresh_reuse", now)
            db.commit()
            return invalid_refresh_response("Refresh session was revoked")

        replacement_token = opaque_token()
        csrf_token = opaque_token()
        replacement = new_refresh_row(current.user_id, current.session_id, replacement_token, expiry)
        db.add(replacement)
        db.flush()
        current.consumed_at = now
        current.replaced_by_id = replacement.id
        access_token, expires_in = create_access_token(current.user_id, current.session_id)
        db.commit()
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Refresh-token rotation failed")
        raise HTTPException(status_code=503, detail="Session refresh is temporarily unavailable") from exc
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    set_auth_cookies(response, replacement_token, csrf_token, expiry)
    return TokenResponse(access_token=access_token, expires_in=expires_in)


@router.post("/logout", response_model=APIResponse[MessageResponse], summary="Revoke the current browser session")
def logout(request: Request, response: Response, db: Session = Depends(get_db)) -> dict[str, object]:
    validate_origin(request)
    presented = request.cookies.get(REFRESH_COOKIE)
    if presented:
        validate_csrf(request)
        try:
            current = db.scalar(select(AuthSession).where(AuthSession.token_hash == token_hash(presented)).with_for_update())
            if current is not None:
                revoke_session(db, current.session_id, "logout")
                db.commit()
        except SQLAlchemyError as exc:
            db.rollback()
            logger.error("Logout session revocation failed")
            raise HTTPException(status_code=503, detail="Logout is temporarily unavailable") from exc
    clear_auth_cookies(response)
    response.headers["Cache-Control"] = "no-store"
    return {"success": True, "data": {"message": "Signed out"}}


@router.post(
    "/change-password",
    response_model=APIResponse[MessageResponse],
    responses={
        400: {"description": "Current password is incorrect"},
        401: {"description": "Authentication is required"},
        422: {"description": "New password does not meet requirements"},
        503: {"description": "Password update service is unavailable"},
    },
    summary="Change the authenticated user's password",
)
def change_password(
    request: PasswordChangeRequest,
    response: Response,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    if not verify_password(request.current_password.get_secret_value(), user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    user.hashed_password = hash_password(request.new_password.get_secret_value())
    revoke_user_sessions(db, user.id, "password_change")
    try:
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Password update database operation failed")
        raise HTTPException(status_code=503, detail="Password update is temporarily unavailable") from exc
    clear_auth_cookies(response)
    return {"success": True, "data": {"message": "Password updated"}}
