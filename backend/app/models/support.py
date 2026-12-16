import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class SupportTicket(Base):
    __tablename__ = "support_tickets"
    __table_args__ = (
        CheckConstraint("priority IN ('low', 'medium', 'high')", name="ck_support_ticket_priority"),
        CheckConstraint("status IN ('open', 'in_progress', 'waiting_for_user', 'resolved', 'closed')", name="ck_support_ticket_status"),
        CheckConstraint("category IN ('account_login', 'business_recommendations', 'government_schemes', 'financial_planner', 'technical_problems', 'other')", name="ck_support_ticket_category"),
        Index("ix_support_tickets_user_created", "user_id", "created_at"),
        Index("ix_support_tickets_status_priority", "status", "priority"),
    )

    sequence_number: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), unique=True, nullable=False, default=uuid.uuid4)
    reference_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    subject: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(48), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(10), nullable=False, default="medium", server_default="medium")
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="open", server_default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    activities: Mapped[list["SupportTicketActivity"]] = relationship(
        back_populates="ticket", cascade="all, delete-orphan", order_by="SupportTicketActivity.activity_number"
    )


class SupportTicketActivity(Base):
    __tablename__ = "support_ticket_activities"
    __table_args__ = (
        CheckConstraint("actor_type IN ('user', 'admin', 'system')", name="ck_support_ticket_activity_actor_type"),
        CheckConstraint("event_type IN ('created', 'response', 'status_changed', 'priority_changed')", name="ck_support_ticket_activity_event_type"),
        Index("ix_support_ticket_activity_ticket_created", "ticket_sequence_number", "created_at"),
    )

    activity_number: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), unique=True, nullable=False, default=uuid.uuid4)
    ticket_sequence_number: Mapped[int] = mapped_column(
        Integer, ForeignKey("support_tickets.sequence_number", ondelete="CASCADE"), nullable=False
    )
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    actor_type: Mapped[str] = mapped_column(String(8), nullable=False)
    event_type: Mapped[str] = mapped_column(String(24), nullable=False)
    message: Mapped[str | None] = mapped_column(Text)
    from_status: Mapped[str | None] = mapped_column(String(24))
    to_status: Mapped[str | None] = mapped_column(String(24))
    from_priority: Mapped[str | None] = mapped_column(String(10))
    to_priority: Mapped[str | None] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    ticket: Mapped[SupportTicket] = relationship(back_populates="activities")
