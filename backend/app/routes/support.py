import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.connection import get_db
from app.dependencies.auth import CurrentUser
from app.models.user import User
from app.schemas.support import (
    SupportCategory,
    SupportTicketAdminUpdate,
    SupportTicketCreate,
    SupportTicketEnvelope,
    SupportTicketListPage,
    SupportTicketListPageEnvelope,
    SupportTicketPage,
    SupportTicketPageEnvelope,
    SupportTicketRead,
    TicketPriority,
    TicketStatus,
)
from app.services.support import (
    create_ticket,
    get_user_ticket,
    list_admin_tickets,
    list_user_tickets,
    update_admin_ticket,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/support", tags=["support tickets"])


def require_support_admin(
    user: CurrentUser,
    settings: Annotated[Settings, Depends(get_settings)],
) -> User:
    if user.email.lower() not in settings.support_admin_emails:
        raise HTTPException(status_code=403, detail="Administrator access required")
    return user


@router.post("/tickets", response_model=SupportTicketEnvelope, status_code=201)
def submit_support_ticket(
    request: SupportTicketCreate,
    user: CurrentUser,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        ticket = create_ticket(db, user, request)
    except SQLAlchemyError as exc:
        db.rollback()
        original = getattr(exc, "orig", None)
        sqlstate = getattr(original, "sqlstate", None) or getattr(original, "pgcode", None)
        # Log only a safe failure category. SQL text, bound parameters, user
        # content, connection URLs, and credentials must never enter logs.
        logger.error(
            "Support ticket creation database operation failed (%s, SQLSTATE=%s)",
            type(exc).__name__,
            sqlstate or "unavailable",
        )
        raise HTTPException(status_code=503, detail="Support ticket could not be submitted") from exc
    except Exception as exc:
        db.rollback()
        logger.error("Support ticket creation failed: %s", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Support ticket could not be submitted") from exc
    return {"success": True, "data": SupportTicketRead.model_validate(ticket)}


@router.get("/tickets", response_model=SupportTicketPageEnvelope)
def my_support_tickets(
    user: CurrentUser,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    reference: str | None = Query(default=None, min_length=1, max_length=32),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        items, total = list_user_tickets(db, user.id, limit=limit, offset=offset, reference=reference)
    except SQLAlchemyError as exc:
        logger.error("Support ticket list database operation failed")
        raise HTTPException(status_code=503, detail="Support tickets are temporarily unavailable") from exc
    return {"success": True, "data": SupportTicketPage(
        items=[SupportTicketRead.model_validate(ticket) for ticket in items], total=total, limit=limit, offset=offset
    )}


@router.get("/tickets/{reference_number}", response_model=SupportTicketEnvelope)
def support_ticket_detail(reference_number: str, user: CurrentUser, db: Session = Depends(get_db)) -> dict[str, object]:
    try:
        ticket = get_user_ticket(db, user.id, reference_number)
    except SQLAlchemyError as exc:
        logger.error("Support ticket detail database operation failed")
        raise HTTPException(status_code=503, detail="Support ticket is temporarily unavailable") from exc
    if ticket is None:
        raise HTTPException(status_code=404, detail="Support ticket not found")
    return {"success": True, "data": SupportTicketRead.model_validate(ticket)}


@router.get("/admin/tickets", response_model=SupportTicketListPageEnvelope)
def all_support_tickets(
    admin: User = Depends(require_support_admin),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    search: str | None = Query(default=None, min_length=1, max_length=160),
    status: TicketStatus | None = None,
    category: SupportCategory | None = None,
    priority: TicketPriority | None = None,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        items, total = list_admin_tickets(
            db, limit=limit, offset=offset, search=search, status=status, category=category, priority=priority
        )
    except SQLAlchemyError as exc:
        logger.error("Support admin ticket list database operation failed")
        raise HTTPException(status_code=503, detail="Support tickets are temporarily unavailable") from exc
    return {"success": True, "data": SupportTicketListPage(
        items=[SupportTicketRead.model_validate(ticket) for ticket in items], total=total, limit=limit, offset=offset
    )}


@router.patch("/admin/tickets/{reference_number}", response_model=SupportTicketEnvelope)
def manage_support_ticket(
    reference_number: str,
    request: SupportTicketAdminUpdate,
    admin: User = Depends(require_support_admin),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    try:
        ticket = update_admin_ticket(db, reference_number, admin, request)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Support ticket management database operation failed")
        raise HTTPException(status_code=503, detail="Support ticket could not be updated") from exc
    if ticket is None:
        raise HTTPException(status_code=404, detail="Support ticket not found")
    return {"success": True, "data": SupportTicketRead.model_validate(ticket)}
