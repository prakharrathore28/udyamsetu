import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.auth import CurrentUser
from app.models.user import User
from app.schemas.financial_history import (
    FinancialRecordDelete,
    FinancialRecordDeleteEnvelope,
    FinancialRecordEnvelope,
    FinancialRecordList,
    FinancialRecordListEnvelope,
    FinancialRecordRead,
)
from app.services.financial_records import (
    delete_user_financial_record,
    get_user_financial_record,
    list_user_financial_records,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/financial-history", tags=["financial history"])


@router.get("", response_model=FinancialRecordListEnvelope, summary="List the authenticated user's saved calculations")
def financial_history(
    user: CurrentUser,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        records, total = list_user_financial_records(db, user.id, limit=limit, offset=offset)
    except SQLAlchemyError as exc:
        logger.error("Financial history list database operation failed")
        raise HTTPException(status_code=503, detail="Financial history is temporarily unavailable") from exc
    return {
        "success": True,
        "data": FinancialRecordList(
            items=[FinancialRecordRead.model_validate(record) for record in records],
            total=total,
            limit=limit,
            offset=offset,
        ),
    }


@router.get("/{record_id}", response_model=FinancialRecordEnvelope, summary="Read an owned saved calculation")
def financial_history_detail(
    record_id: UUID,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        record = get_user_financial_record(db, user.id, record_id)
    except SQLAlchemyError as exc:
        logger.error("Financial history detail database operation failed")
        raise HTTPException(status_code=503, detail="Financial history is temporarily unavailable") from exc
    if record is None:
        raise HTTPException(status_code=404, detail="Financial record not found")
    return {"success": True, "data": FinancialRecordRead.model_validate(record)}


@router.delete("/{record_id}", response_model=FinancialRecordDeleteEnvelope, summary="Delete an owned saved calculation")
def remove_financial_history_record(
    record_id: UUID,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        deleted = delete_user_financial_record(db, user.id, record_id)
    except SQLAlchemyError as exc:
        logger.error("Financial history delete database operation failed")
        raise HTTPException(status_code=503, detail="Financial record could not be deleted") from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Financial record not found")
    return {"success": True, "data": FinancialRecordDelete(id=record_id)}
