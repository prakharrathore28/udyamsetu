import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.ai import get_ai_provider
from app.dependencies.assistant_limits import enforce_user_assistant_rate_limit
from app.dependencies.auth import CurrentUser
from app.models.business import BusinessIdea
from app.models.part4 import BusinessPlan
from app.models.user import User
from app.schemas.common import APIResponse
from app.schemas.part4 import (
    BusinessPlanCreateRequest,
    BusinessPlanEnvelope,
    BusinessPlanGenerateRequest,
    BusinessPlanList,
    BusinessPlanListEnvelope,
    BusinessPlanRead,
    BusinessPlanUpdateRequest,
    Language,
)
from app.services.ai.provider import (
    AIProviderConfigurationError,
    AIProviderInvalidResponse,
    AIProviderModelNotFound,
    AIProviderNetworkError,
    AIProviderRateLimited,
    AIProviderTimeout,
    AIProviderUnavailable,
    TextGenerationProvider,
)
from app.services.business_plans import generate_business_plan, get_owned_business_plan, list_business_plans

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/business-plans", tags=["business plans"])


def _verify_business_idea(db: Session, business_idea_id: UUID | None) -> None:
    if business_idea_id is not None and db.scalar(
        select(BusinessIdea.id).where(BusinessIdea.id == business_idea_id, BusinessIdea.is_active.is_(True))
    ) is None:
        raise HTTPException(status_code=404, detail="Business idea not found")


@router.post(
    "/generate",
    response_model=BusinessPlanEnvelope,
    status_code=status.HTTP_201_CREATED,
    summary="Generate and save an AI-assisted business plan",
    dependencies=[Depends(enforce_user_assistant_rate_limit)],
)
def generate_plan(
    request: BusinessPlanGenerateRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
    provider: TextGenerationProvider | None = Depends(get_ai_provider),
) -> dict[str, object]:
    if provider is None:
        raise HTTPException(status_code=503, detail="AI plan generation is not configured")
    language: Language = request.language or user.preferred_language
    try:
        plan = generate_business_plan(db=db, user=user, request=request, language=language, provider=provider)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Business idea not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except AIProviderTimeout as exc:
        raise HTTPException(status_code=504, detail="AI provider timed out; try again shortly") from exc
    except AIProviderConfigurationError as exc:
        raise HTTPException(status_code=503, detail="AI provider credentials are invalid") from exc
    except AIProviderRateLimited as exc:
        raise HTTPException(status_code=503, detail="AI provider rate limit reached; try again shortly") from exc
    except AIProviderModelNotFound as exc:
        raise HTTPException(status_code=503, detail="Configured AI model is unavailable") from exc
    except AIProviderNetworkError as exc:
        raise HTTPException(status_code=503, detail="AI provider could not be reached") from exc
    except AIProviderInvalidResponse as exc:
        raise HTTPException(status_code=502, detail="AI provider returned an invalid plan response") from exc
    except AIProviderUnavailable as exc:
        raise HTTPException(status_code=503, detail="AI provider is temporarily unavailable") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail="Business plan service is temporarily unavailable") from exc
    except Exception as exc:
        db.rollback()
        logger.error("Business plan generation failed: %s", type(exc).__name__)
        raise HTTPException(status_code=502, detail="Business plan generation failed") from exc
    return {"success": True, "data": plan}


@router.post(
    "",
    response_model=BusinessPlanEnvelope,
    status_code=status.HTTP_201_CREATED,
    summary="Save a validated business plan",
)
def create_plan(
    request: BusinessPlanCreateRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        _verify_business_idea(db, request.business_idea_id)
        plan = BusinessPlan(
            user_id=user.id,
            business_idea_id=request.business_idea_id,
            title=request.title.strip(),
            language=request.language,
            plan_data=request.plan_data.model_dump(mode="json"),
        )
        db.add(plan)
        db.commit()
        db.refresh(plan)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Business plan create failed")
        raise HTTPException(status_code=503, detail="Business plan service is temporarily unavailable") from exc
    return {"success": True, "data": BusinessPlanRead.model_validate(plan)}


@router.get("", response_model=BusinessPlanListEnvelope, summary="List the current user's business plans")
def plans(
    user: CurrentUser,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        items, total = list_business_plans(db, user, limit=limit, offset=offset)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Business plans are temporarily unavailable") from exc
    return {"success": True, "data": BusinessPlanList(items=items, total=total)}


@router.get("/{plan_id}", response_model=BusinessPlanEnvelope, summary="Get an owned business plan")
def plan_detail(plan_id: UUID, user: CurrentUser, db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        plan = get_owned_business_plan(db, user, plan_id)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Business plans are temporarily unavailable") from exc
    if plan is None:
        raise HTTPException(status_code=404, detail="Business plan not found")
    return {"success": True, "data": BusinessPlanRead.model_validate(plan)}


@router.put("/{plan_id}", response_model=BusinessPlanEnvelope, summary="Update an owned business plan")
def update_plan(
    plan_id: UUID,
    request: BusinessPlanUpdateRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        plan = get_owned_business_plan(db, user, plan_id)
        if plan is None:
            raise HTTPException(status_code=404, detail="Business plan not found")
        if request.title is not None:
            plan.title = request.title.strip()
        if request.language is not None:
            plan.language = request.language
        if request.plan_data is not None:
            plan.plan_data = request.plan_data.model_dump(mode="json")
        db.commit()
        db.refresh(plan)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Business plan update failed")
        raise HTTPException(status_code=503, detail="Business plan service is temporarily unavailable") from exc
    return {"success": True, "data": BusinessPlanRead.model_validate(plan)}


@router.delete("/{plan_id}", response_model=APIResponse[dict[str, str]], summary="Delete an owned business plan")
def delete_plan(plan_id: UUID, user: CurrentUser, db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        plan = get_owned_business_plan(db, user, plan_id)
        if plan is None:
            raise HTTPException(status_code=404, detail="Business plan not found")
        db.delete(plan)
        db.commit()
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Business plan delete failed")
        raise HTTPException(status_code=503, detail="Business plan service is temporarily unavailable") from exc
    return {"success": True, "data": {"message": "Business plan deleted"}}
