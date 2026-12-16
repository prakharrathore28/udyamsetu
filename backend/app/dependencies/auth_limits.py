from fastapi import HTTPException, Request

from app.services.assistant_rate_limit import auth_login_limiter


def enforce_login_rate_limit(request: Request) -> None:
    client_host = request.client.host if request.client else "unknown"
    if not auth_login_limiter().allow(client_host):
        raise HTTPException(status_code=429, detail="Too many sign-in attempts; try again shortly")
