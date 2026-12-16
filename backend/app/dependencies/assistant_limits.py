from fastapi import HTTPException

from app.dependencies.auth import CurrentUser
from app.services.assistant_rate_limit import assistant_limiter


def enforce_user_assistant_rate_limit(user: CurrentUser) -> None:
    if not assistant_limiter().allow(str(user.id)):
        raise HTTPException(status_code=429, detail="Assistant request limit reached; try again shortly")
