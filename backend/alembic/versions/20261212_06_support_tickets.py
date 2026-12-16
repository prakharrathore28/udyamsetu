"""Create authenticated support tickets and their activity history."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261212_06"
down_revision: Union[str, None] = "20261212_05"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "support_tickets",
        sa.Column("sequence_number", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("reference_number", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("subject", sa.String(length=160), nullable=False),
        sa.Column("category", sa.String(length=48), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("priority", sa.String(length=10), server_default="medium", nullable=False),
        sa.Column("status", sa.String(length=24), server_default="open", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("priority IN ('low', 'medium', 'high')", name="ck_support_ticket_priority"),
        sa.CheckConstraint("status IN ('open', 'in_progress', 'waiting_for_user', 'resolved', 'closed')", name="ck_support_ticket_status"),
        sa.CheckConstraint("category IN ('account_login', 'business_recommendations', 'government_schemes', 'financial_planner', 'technical_problems', 'other')", name="ck_support_ticket_category"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_support_tickets_user_id_users", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("sequence_number", name="pk_support_tickets"),
        sa.UniqueConstraint("id", name="uq_support_tickets_id"),
        sa.UniqueConstraint("reference_number", name="uq_support_tickets_reference_number"),
    )
    op.create_index("ix_support_tickets_user_created", "support_tickets", ["user_id", "created_at"])
    op.create_index("ix_support_tickets_status_priority", "support_tickets", ["status", "priority"])
    op.create_table(
        "support_ticket_activities",
        sa.Column("activity_number", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("ticket_sequence_number", sa.Integer(), nullable=False),
        sa.Column("actor_user_id", sa.Uuid(), nullable=True),
        sa.Column("actor_type", sa.String(length=8), nullable=False),
        sa.Column("event_type", sa.String(length=24), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("from_status", sa.String(length=24), nullable=True),
        sa.Column("to_status", sa.String(length=24), nullable=True),
        sa.Column("from_priority", sa.String(length=10), nullable=True),
        sa.Column("to_priority", sa.String(length=10), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("actor_type IN ('user', 'admin', 'system')", name="ck_support_ticket_activity_actor_type"),
        sa.CheckConstraint("event_type IN ('created', 'response', 'status_changed', 'priority_changed')", name="ck_support_ticket_activity_event_type"),
        sa.ForeignKeyConstraint(["ticket_sequence_number"], ["support_tickets.sequence_number"], name="fk_support_ticket_activity_ticket", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"], name="fk_support_ticket_activity_actor", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("activity_number", name="pk_support_ticket_activities"),
        sa.UniqueConstraint("id", name="uq_support_ticket_activities_id"),
    )
    op.create_index("ix_support_ticket_activity_ticket_created", "support_ticket_activities", ["ticket_sequence_number", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_support_ticket_activity_ticket_created", table_name="support_ticket_activities")
    op.drop_table("support_ticket_activities")
    op.drop_index("ix_support_tickets_status_priority", table_name="support_tickets")
    op.drop_index("ix_support_tickets_user_created", table_name="support_tickets")
    op.drop_table("support_tickets")
