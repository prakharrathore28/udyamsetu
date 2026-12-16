import logging
from typing import Any
from uuid import UUID

from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.business import FinancialRecord
from app.models.user import User

logger = logging.getLogger(__name__)


def save_calculation_if_authenticated(
    db: Session,
    user: User | None,
    record_type: str,
    inputs: Any,
    results: Any,
    business_idea_id: UUID | None = None,
) -> None:
    if user is None:
        return
    record = FinancialRecord(
        user_id=user.id,
        business_idea_id=business_idea_id,
        record_type=record_type,
        inputs=jsonable_encoder(inputs),
        results=jsonable_encoder(results),
    )
    db.add(record)
    try:
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Financial calculation record could not be saved")
        raise exc


def list_user_financial_records(
    db: Session, user_id: UUID, *, limit: int, offset: int
) -> tuple[list[FinancialRecord], int]:
    total = db.scalar(
        select(func.count()).select_from(FinancialRecord).where(FinancialRecord.user_id == user_id)
    ) or 0
    records = db.scalars(
        select(FinancialRecord)
        .where(FinancialRecord.user_id == user_id)
        .order_by(FinancialRecord.created_at.desc(), FinancialRecord.id.desc())
        .limit(limit)
        .offset(offset)
    ).all()
    return list(records), total


def get_user_financial_record(db: Session, user_id: UUID, record_id: UUID) -> FinancialRecord | None:
    return db.scalar(
        select(FinancialRecord).where(
            FinancialRecord.id == record_id,
            FinancialRecord.user_id == user_id,
        )
    )


def delete_user_financial_record(db: Session, user_id: UUID, record_id: UUID) -> bool:
    record = get_user_financial_record(db, user_id, record_id)
    if record is None:
        return False
    db.delete(record)
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise
    return True
