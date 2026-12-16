from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.common import APIResponse


FinancialRecordType = Literal["investment", "profit", "emi", "break_even"]


class FinancialRecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    record_type: FinancialRecordType
    inputs: dict[str, Any]
    results: dict[str, Any]
    created_at: datetime


class FinancialRecordList(BaseModel):
    items: list[FinancialRecordRead]
    total: int
    limit: int
    offset: int


class FinancialRecordListEnvelope(APIResponse[FinancialRecordList]):
    pass


class FinancialRecordEnvelope(APIResponse[FinancialRecordRead]):
    pass


class FinancialRecordDelete(BaseModel):
    id: UUID


class FinancialRecordDeleteEnvelope(APIResponse[FinancialRecordDelete]):
    pass
