import logging
import uuid
from datetime import datetime

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.support import SupportTicket, SupportTicketActivity
from app.models.user import User
from app.schemas.support import SupportTicketAdminUpdate, SupportTicketCreate

logger = logging.getLogger(__name__)


def _ticket_query():
    return select(SupportTicket).options(selectinload(SupportTicket.activities))


def _pending_reference() -> str:
    """Return a transaction-unique placeholder that fits VARCHAR(32)."""
    return f"P-{uuid.uuid4().hex[:30]}"


def create_ticket(db: Session, user: User, request: SupportTicketCreate) -> SupportTicket:
    ticket = SupportTicket(
        id=uuid.uuid4(),
        reference_number=_pending_reference(),
        user_id=user.id,
        subject=request.subject,
        category=request.category,
        description=request.description,
        priority=request.priority,
        status="open",
    )
    db.add(ticket)
    try:
        # The database sequence allocates a concurrency-safe number. Both this
        # insert and the final public reference are committed atomically.
        db.flush()
        year = ticket.created_at.year if ticket.created_at else datetime.now().year
        ticket.reference_number = f"UDY-{year}-{ticket.sequence_number:05d}"
        db.add(SupportTicketActivity(
            ticket_sequence_number=ticket.sequence_number,
            actor_user_id=user.id,
            actor_type="user",
            event_type="created",
            message=request.description,
            to_status="open",
            to_priority=request.priority,
        ))
        db.commit()
        db.refresh(ticket)
        return ticket
    except Exception:
        db.rollback()
        raise


def list_user_tickets(db: Session, user_id, *, limit: int, offset: int, reference: str | None):
    filters = [SupportTicket.user_id == user_id]
    if reference:
        filters.append(SupportTicket.reference_number.ilike(f"%{reference.strip()}%"))
    total = db.scalar(select(func.count()).select_from(SupportTicket).where(*filters)) or 0
    items = db.scalars(
        _ticket_query().where(*filters).order_by(SupportTicket.updated_at.desc(), SupportTicket.sequence_number.desc())
        .limit(limit).offset(offset)
    ).all()
    return list(items), total


def get_user_ticket(db: Session, user_id, reference: str) -> SupportTicket | None:
    return db.scalar(
        _ticket_query().where(SupportTicket.user_id == user_id, SupportTicket.reference_number == reference.upper())
    )


def list_admin_tickets(db: Session, *, limit: int, offset: int, search: str | None, status: str | None, category: str | None, priority: str | None):
    filters = []
    if search:
        term = f"%{search.strip()}%"
        filters.append(or_(SupportTicket.reference_number.ilike(term), SupportTicket.subject.ilike(term)))
    if status:
        filters.append(SupportTicket.status == status)
    if category:
        filters.append(SupportTicket.category == category)
    if priority:
        filters.append(SupportTicket.priority == priority)
    total = db.scalar(select(func.count()).select_from(SupportTicket).where(*filters)) or 0
    items = db.scalars(
        _ticket_query().where(*filters).order_by(SupportTicket.updated_at.desc(), SupportTicket.sequence_number.desc())
        .limit(limit).offset(offset)
    ).all()
    return list(items), total


def update_admin_ticket(db: Session, reference: str, admin: User, request: SupportTicketAdminUpdate) -> SupportTicket | None:
    ticket = db.scalar(
        _ticket_query().where(SupportTicket.reference_number == reference.upper()).with_for_update()
    )
    if ticket is None:
        return None
    events: list[SupportTicketActivity] = []
    if request.status is not None and request.status != ticket.status:
        events.append(SupportTicketActivity(
            ticket_sequence_number=ticket.sequence_number, actor_user_id=admin.id, actor_type="admin",
            event_type="status_changed", from_status=ticket.status, to_status=request.status,
        ))
        ticket.status = request.status
    if request.priority is not None and request.priority != ticket.priority:
        events.append(SupportTicketActivity(
            ticket_sequence_number=ticket.sequence_number, actor_user_id=admin.id, actor_type="admin",
            event_type="priority_changed", from_priority=ticket.priority, to_priority=request.priority,
        ))
        ticket.priority = request.priority
    if request.response is not None:
        events.append(SupportTicketActivity(
            ticket_sequence_number=ticket.sequence_number, actor_user_id=admin.id, actor_type="admin",
            event_type="response", message=request.response,
        ))
    if events:
        ticket.activities.extend(events)
        try:
            db.commit()
            db.refresh(ticket)
        except Exception:
            db.rollback()
            raise
    return ticket
