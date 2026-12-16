from datetime import UTC, datetime, timedelta
from dataclasses import dataclass
from uuid import UUID

import jwt

from app.core.config import get_settings

ALGORITHM = "HS256"


class TokenConfigurationError(RuntimeError):
    """Raised when JWT signing is requested without a sufficiently strong secret."""


def signing_secret() -> str:
    secret = get_settings().secret_key
    if len(secret.encode("utf-8")) < 32:
        raise TokenConfigurationError("JWT signing secret is not configured")
    return secret


@dataclass(frozen=True)
class AccessTokenClaims:
    user_id: UUID
    session_id: UUID


def create_access_token(user_id: UUID, session_id: UUID) -> tuple[str, int]:
    settings = get_settings()
    expires_in = settings.access_token_expire_minutes * 60
    now = datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "sid": str(session_id),
        "iat": now,
        "exp": now + timedelta(seconds=expires_in),
        "type": "access",
    }
    return jwt.encode(claims, signing_secret(), algorithm=ALGORITHM), expires_in


def decode_access_token(token: str) -> AccessTokenClaims:
    claims = jwt.decode(
        token,
        signing_secret(),
        algorithms=[ALGORITHM],
        options={"require": ["sub", "sid", "iat", "exp"]},
    )
    if claims.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")
    try:
        return AccessTokenClaims(user_id=UUID(claims["sub"]), session_id=UUID(claims["sid"]))
    except (ValueError, TypeError, KeyError) as exc:
        raise jwt.InvalidTokenError("Invalid token subject") from exc
