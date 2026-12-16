from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.business import BusinessIdea
from app.schemas.common import APIResponse
from app.schemas.part4 import (
    GovernmentSchemeListEnvelope,
    GovernmentSchemeRead,
    SchemeRecommendationEnvelope,
    SchemeRecommendationList,
    SchemeRecommendationRequest,
    SchemeList,
)
from app.services.government_schemes import get_scheme, list_schemes, recommend_schemes

router = APIRouter(prefix="/schemes", tags=["government scheme advisory"])


@router.get("", response_model=GovernmentSchemeListEnvelope, summary="List government scheme references")
def schemes(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        all_schemes = list_schemes(db)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Scheme information is temporarily unavailable") from exc
    page = all_schemes[offset:offset + limit]
    return {"success": True, "data": SchemeList(items=page, total=len(all_schemes))}


@router.post("/recommend", response_model=SchemeRecommendationEnvelope, summary="Find potentially relevant schemes")
def scheme_recommendations(
    request: SchemeRecommendationRequest,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        recommendations = recommend_schemes(db, request)
        if request.business_idea_id is not None and not db.scalar(
            select(BusinessIdea.id).where(BusinessIdea.id == request.business_idea_id)
        ):
            raise HTTPException(status_code=404, detail="Business idea not found")
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Scheme recommendations are temporarily unavailable") from exc
    return {"success": True, "data": SchemeRecommendationList(items=recommendations)}


@router.get("/{scheme_id}", response_model=APIResponse[GovernmentSchemeRead], summary="Get scheme details")
def scheme_detail(scheme_id: str, db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        scheme = get_scheme(db, scheme_id)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Scheme information is temporarily unavailable") from exc
    if scheme is None:
        raise HTTPException(status_code=404, detail="Government scheme not found")
    return {"success": True, "data": scheme}
