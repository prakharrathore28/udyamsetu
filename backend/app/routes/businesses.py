import logging
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.database.connection import get_db
from app.dependencies.auth import CurrentUser
from app.models.business import BusinessIdea, SavedBusiness
from app.models.user import User
from app.schemas.business import (
    BusinessCategoryListEnvelope,
    BusinessIdeaPage,
    BusinessIdeaPageEnvelope,
    BusinessIdeaRead,
    FeasibilityEnvelope,
    FeasibilityRequest,
    FeasibilityResult,
    RecommendationsEnvelope,
    RecommendationsRequest,
    RecommendationsResult,
    SaveBusinessRequest,
    SavedBusinessList,
    SavedBusinessListEnvelope,
    SavedBusinessRead,
    MarketEvidenceEnvelope,
    MarketEvidenceList,
    MarketEvidenceRead,
)
from app.schemas.common import APIResponse
from app.services.business_catalog import (
    all_active_business_ideas,
    get_business_idea,
    list_business_ideas,
    list_categories,
)
from app.services.business_scoring import feasibility_analysis, recommendation_details, RECOMMENDATION_WEIGHTS
from app.services.market_evidence import list_market_evidence

logger = logging.getLogger(__name__)
router = APIRouter(tags=["businesses"])


@router.get("/business-categories", response_model=BusinessCategoryListEnvelope, summary="List active business categories")
def business_categories(db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        categories = list_categories(db)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Business catalog is temporarily unavailable") from exc
    return {"success": True, "data": categories}


@router.get("/businesses", response_model=BusinessIdeaPageEnvelope, summary="Search the business catalog")
def businesses(
    category: str | None = Query(default=None, max_length=80),
    min_investment: Decimal | None = Query(default=None, ge=0),
    max_investment: Decimal | None = Query(default=None, ge=0),
    search: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    if min_investment is not None and max_investment is not None and min_investment > max_investment:
        raise HTTPException(status_code=422, detail="min_investment cannot exceed max_investment")
    try:
        ideas, total = list_business_ideas(
            db,
            category_slug=category,
            minimum_budget=min_investment,
            maximum_budget=max_investment,
            search=search,
            limit=limit,
            offset=offset,
        )
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Business catalog is temporarily unavailable") from exc
    return {"success": True, "data": BusinessIdeaPage(items=ideas, total=total, limit=limit, offset=offset)}


@router.post("/businesses/feasibility", response_model=FeasibilityEnvelope, summary="Assess business feasibility")
def assess_feasibility(request: FeasibilityRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        idea = get_business_idea(db, request.business_idea_id)
        if idea is None:
            raise HTTPException(status_code=404, detail="Business idea not found")
        evidence = list_market_evidence(
            db, state=request.state, district=request.district, village=request.village,
            category_slug=idea.category.slug,
        ) if request.state else []
        result = FeasibilityResult(
            business_idea=idea,
            **feasibility_analysis(idea, request),
            market_evidence_status="available" if evidence else "unavailable",
            market_evidence_notice=(
                "Source-attributed observations are attached below; they are context, not proof of future demand."
                if evidence else "No source-attributed local market observations match this location and category. Local demand and competition were not verified."
            ),
            market_evidence=[MarketEvidenceRead.model_validate(item) for item in evidence],
        )
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Business assessment is temporarily unavailable") from exc
    return {"success": True, "data": result}


@router.post(
    "/businesses/recommendations",
    response_model=RecommendationsEnvelope,
    summary="Get explainable business recommendations",
    responses={401: {"description": "Authentication is required"}},
)
def recommendations(
    request: RecommendationsRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    del user  # Authentication is required; user preferences are supplied explicitly in this request.
    try:
        ideas = all_active_business_ideas(db)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Business recommendations are temporarily unavailable") from exc
    ranked = sorted(
        ((idea, recommendation_details(idea, request)) for idea in ideas),
        key=lambda pair: (-pair[1]["recommendation_score"], pair[0].slug),
    )[: request.limit]
    items = []
    for idea, details in ranked:
        evidence = list_market_evidence(
            db, state=request.state, district=request.district, village=request.village,
            category_slug=idea.category.slug,
        ) if request.state else []
        items.append({
            "business": idea,
            **details,
            "market_evidence_status": "available" if evidence else "unavailable",
            "market_evidence_notice": (
                "Source-attributed observations are attached in the market evidence endpoint; they are context, not a demand prediction."
                if evidence else "No source-attributed local market observations match this location and category. Local demand and competition were not verified."
            ),
            "market_evidence": [MarketEvidenceRead.model_validate(item) for item in evidence],
        })
    result = RecommendationsResult(weights=RECOMMENDATION_WEIGHTS, items=items)
    return {"success": True, "data": result}


@router.get("/market-evidence", response_model=MarketEvidenceEnvelope, summary="Read source-attributed local market observations")
def market_evidence(
    state: str = Query(min_length=2, max_length=100),
    district: str | None = Query(default=None, min_length=2, max_length=120),
    village: str | None = Query(default=None, min_length=2, max_length=160),
    category: str | None = Query(default=None, max_length=80),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        records = list_market_evidence(
            db, state=state, district=district, village=village, category_slug=category, limit=limit,
        )
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Local market evidence is temporarily unavailable") from exc
    data = MarketEvidenceList(
        status="available" if records else "unavailable",
        records=records,
        message=(
            "Records include their source, geographic coverage, dates, and verification state."
            if records else "No local market evidence has been collected for the requested coverage. No estimate or synthetic result was substituted."
        ),
    )
    return {"success": True, "data": data}


@router.post(
    "/businesses/saved",
    response_model=APIResponse[SavedBusinessRead],
    status_code=status.HTTP_201_CREATED,
    summary="Save a business idea to the authenticated user's list",
    responses={401: {"description": "Authentication is required"}, 404: {"description": "Business idea not found"}, 409: {"description": "Business idea is already saved"}},
)
def save_business(
    request: SaveBusinessRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        idea = get_business_idea(db, request.business_id)
        if idea is None:
            raise HTTPException(status_code=404, detail="Business idea not found")
        saved = SavedBusiness(user_id=user.id, business_id=idea.id)
        db.add(saved)
        db.commit()
        db.refresh(saved)
        return {"success": True, "data": {"created_at": saved.created_at, "business": idea}}
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Business idea is already saved") from exc
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Saved business database operation failed")
        raise HTTPException(status_code=503, detail="Saved businesses are temporarily unavailable") from exc


@router.get(
    "/businesses/saved",
    response_model=SavedBusinessListEnvelope,
    summary="List the authenticated user's saved business ideas",
    responses={401: {"description": "Authentication is required"}},
)
def saved_businesses(user: CurrentUser, db: Session = Depends(get_db)) -> dict[str, object]:
    statement = (
        select(SavedBusiness)
        .where(SavedBusiness.user_id == user.id)
        .options(selectinload(SavedBusiness.business_idea).selectinload(BusinessIdea.category))
        .order_by(SavedBusiness.created_at.desc(), SavedBusiness.business_id)
    )
    try:
        records = list(db.scalars(statement).all())
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Saved businesses are temporarily unavailable") from exc
    items = [SavedBusinessRead(created_at=record.created_at, business=record.business_idea) for record in records]
    return {"success": True, "data": SavedBusinessList(items=items)}


@router.delete(
    "/businesses/saved/{business_id}",
    response_model=APIResponse[dict[str, str]],
    summary="Remove a saved idea from the authenticated user's list",
    responses={401: {"description": "Authentication is required"}, 404: {"description": "Saved idea not found"}},
)
def remove_saved_business(
    business_id: UUID,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        record = db.get(SavedBusiness, (user.id, business_id))
        if record is None:
            raise HTTPException(status_code=404, detail="Saved business idea not found")
        db.delete(record)
        db.commit()
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail="Saved businesses are temporarily unavailable") from exc
    return {"success": True, "data": {"message": "Saved business idea removed"}}


@router.get("/businesses/{business_id}", response_model=APIResponse[BusinessIdeaRead], summary="Get a business idea")
def business_detail(business_id: UUID, db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        idea = get_business_idea(db, business_id)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Business catalog is temporarily unavailable") from exc
    if idea is None:
        raise HTTPException(status_code=404, detail="Business idea not found")
    return {"success": True, "data": idea}
