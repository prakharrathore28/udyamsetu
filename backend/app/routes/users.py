import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.dependencies.auth import CurrentUser
from app.database.connection import get_db
from app.models.user import User
from app.schemas.common import APIResponse
from app.schemas.user import (
    LanguagePreferenceRequest,
    UserPublic,
    UserUpdateRequest,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/users", tags=["users"])


def save_user_update(db: Session, user: User, updates: dict[str, object]) -> User:
    for field, value in updates.items():
        setattr(user, field, value)
    try:
        db.commit()
        db.refresh(user)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("User profile database operation failed")
        raise HTTPException(status_code=503, detail="User profile is temporarily unavailable") from exc
    return user


@router.get(
    "/me",
    response_model=APIResponse[UserPublic],
    responses={401: {"description": "Authentication is required"}, 403: {"description": "Account is inactive"}},
    summary="Get the current user's profile",
)
def get_my_profile(user: CurrentUser) -> dict[str, object]:
    return {"success": True, "data": user}


@router.put(
    "/me",
    response_model=APIResponse[UserPublic],
    responses={401: {"description": "Authentication is required"}, 403: {"description": "Account is inactive"}},
    summary="Update the current user's profile",
)
def update_my_profile(
    request: UserUpdateRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    return {"success": True, "data": save_user_update(db, user, request.model_dump(exclude_unset=True))}


@router.patch(
    "/me/language",
    response_model=APIResponse[UserPublic],
    responses={401: {"description": "Authentication is required"}, 403: {"description": "Account is inactive"}},
    summary="Update the current user's language preference",
)
def update_my_language(
    request: LanguagePreferenceRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    return {
        "success": True,
        "data": save_user_update(db, user, {"preferred_language": request.preferred_language}),
    }
