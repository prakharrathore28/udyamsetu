from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.common import APIResponse

SupportCategory = Literal[
    "account_login", "business_recommendations", "government_schemes",
    "financial_planner", "technical_problems", "other",
]
TicketStatus = Literal["open", "in_progress", "waiting_for_user", "resolved", "closed"]
TicketPriority = Literal["low", "medium", "high"]


class SupportTicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject: Annotated[str, Field(min_length=3, max_length=160)]
    category: SupportCategory
    description: Annotated[str, Field(min_length=10, max_length=5000)]
    priority: TicketPriority = "medium"

    @field_validator("subject", "description")
    @classmethod
    def trim_and_reject_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class SupportTicketAdminUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    response: Annotated[str, Field(min_length=1, max_length=5000)] | None = None

    @field_validator("response")
    @classmethod
    def trim_response(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Response cannot be blank")
        return value

    @model_validator(mode="after")
    def require_update(self) -> "SupportTicketAdminUpdate":
        if not self.model_fields_set or all(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Provide a status, priority, or support response")
        return self


class SupportTicketActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_type: Literal["user", "admin", "system"]
    event_type: Literal["created", "response", "status_changed", "priority_changed"]
    message: str | None
    from_status: str | None
    to_status: str | None
    from_priority: str | None
    to_priority: str | None
    created_at: datetime


class SupportTicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    reference_number: str
    subject: str
    category: SupportCategory
    description: str
    priority: TicketPriority
    status: TicketStatus
    created_at: datetime
    updated_at: datetime
    activities: list[SupportTicketActivityRead] = Field(default_factory=list)


class SupportTicketPage(BaseModel):
    items: list[SupportTicketRead]
    total: int
    limit: int
    offset: int


class SupportTicketListPage(BaseModel):
    items: list[SupportTicketRead]
    total: int
    limit: int
    offset: int


class SupportTicketEnvelope(APIResponse[SupportTicketRead]):
    pass


class SupportTicketPageEnvelope(APIResponse[SupportTicketPage]):
    pass


class SupportTicketListPageEnvelope(APIResponse[SupportTicketListPage]):
    pass
