import logging
from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.auth import OptionalCurrentUser
from app.models.business import BusinessIdea
from app.schemas.business import (
    BreakEvenCalculatorRequest,
    BreakEvenCalculatorResult,
    EmiCalculatorRequest,
    EmiCalculatorResult,
    InvestmentCalculatorRequest,
    InvestmentCalculatorResult,
    ProfitCalculatorRequest,
    ProfitCalculatorResult,
)
from app.schemas.common import APIResponse
from app.services.financial_calculators import (
    calculate_break_even,
    calculate_emi,
    calculate_monthly_profit,
    calculate_startup_investment,
)
from app.services.financial_records import save_calculation_if_authenticated
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/calculators", tags=["financial calculators"])


def calculate_and_record(
    request: Any,
    user: User | None,
    db: Session,
    record_type: str,
    calculation: Callable[[Any], dict[str, Any]],
) -> dict[str, object]:
    if request.save_history and user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sign in to save this calculation to financial history",
            headers={"WWW-Authenticate": "Bearer"},
        )
    business_id = request.business_idea_id
    if business_id is not None:
        try:
            exists = db.scalar(
                select(BusinessIdea.id).where(BusinessIdea.id == business_id, BusinessIdea.is_active.is_(True))
            )
        except SQLAlchemyError as exc:
            logger.error("Calculator business reference lookup failed")
            raise HTTPException(status_code=503, detail="Calculator service is temporarily unavailable") from exc
        if exists is None:
            raise HTTPException(status_code=404, detail="Business idea not found")

    result = calculation(request)
    if user is not None and request.save_history:
        try:
            save_calculation_if_authenticated(
                db,
                user,
                record_type,
                request.model_dump(exclude={"save_history"}),
                result,
                business_id,
            )
        except SQLAlchemyError as exc:
            raise HTTPException(status_code=503, detail="Calculator service is temporarily unavailable") from exc
    return {"success": True, "data": result}


@router.post("/investment", response_model=APIResponse[InvestmentCalculatorResult], summary="Estimate startup investment")
def startup_investment(
    request: InvestmentCalculatorRequest,
    user: OptionalCurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    return calculate_and_record(request, user, db, "investment", calculate_startup_investment)


@router.post("/profit", response_model=APIResponse[ProfitCalculatorResult], summary="Estimate monthly profit")
def monthly_profit(
    request: ProfitCalculatorRequest,
    user: OptionalCurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    return calculate_and_record(request, user, db, "profit", calculate_monthly_profit)


@router.post("/emi", response_model=APIResponse[EmiCalculatorResult], summary="Calculate a reducing-balance loan EMI")
def loan_emi(
    request: EmiCalculatorRequest,
    user: OptionalCurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    return calculate_and_record(request, user, db, "emi", calculate_emi)


@router.post("/break-even", response_model=APIResponse[BreakEvenCalculatorResult], summary="Calculate break-even sales")
def break_even(
    request: BreakEvenCalculatorRequest,
    user: OptionalCurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    return calculate_and_record(request, user, db, "break_even", calculate_break_even)
