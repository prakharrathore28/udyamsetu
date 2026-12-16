"""Add government scheme advisory and owned business plans.

Revision ID: 20261126_03
Revises: 20261126_02
Create Date: 2026-11-26
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261126_03"
down_revision: Union[str, None] = "20261126_02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "government_schemes",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("target_beneficiaries", sa.Text(), nullable=False),
        sa.Column("eligibility_summary", sa.Text(), nullable=False),
        sa.Column("financial_assistance", sa.Text(), nullable=False),
        sa.Column("benefits", sa.JSON(), nullable=False),
        sa.Column("required_documents", sa.JSON(), nullable=False),
        sa.Column("document_checklist_status", sa.String(length=240), nullable=False),
        sa.Column("application_process", sa.Text(), nullable=False),
        sa.Column("official_source_url", sa.String(length=500), nullable=False),
        sa.Column("verification_status", sa.String(length=32), nullable=False),
        sa.Column("status_note", sa.Text(), nullable=False),
        sa.Column("last_verified_at", sa.Date(), nullable=False),
        sa.Column("business_tags", sa.JSON(), nullable=False),
        sa.Column("beneficiary_tags", sa.JSON(), nullable=False),
        sa.Column("states", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "verification_status IN ('verified', 'requires_verification')",
            name="ck_government_schemes_verification_status",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_government_schemes_slug", "government_schemes", ["slug"], unique=True)
    op.create_index("ix_government_schemes_active_name", "government_schemes", ["is_active", "name"])

    op.create_table(
        "business_plans",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("business_idea_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("language", sa.String(length=2), nullable=False),
        sa.Column("plan_data", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("language IN ('en', 'hi', 'ur', 'mr')", name="ck_business_plans_language"),
        sa.ForeignKeyConstraint(["business_idea_id"], ["business_ideas.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_business_plans_user_id", "business_plans", ["user_id"])
    op.create_index("ix_business_plans_user_updated", "business_plans", ["user_id", "updated_at"])
    op.create_index("ix_business_plans_business_idea", "business_plans", ["business_idea_id"])


def downgrade() -> None:
    op.drop_index("ix_business_plans_business_idea", table_name="business_plans")
    op.drop_index("ix_business_plans_user_updated", table_name="business_plans")
    op.drop_index("ix_business_plans_user_id", table_name="business_plans")
    op.drop_table("business_plans")
    op.drop_index("ix_government_schemes_active_name", table_name="government_schemes")
    op.drop_index("ix_government_schemes_slug", table_name="government_schemes")
    op.drop_table("government_schemes")
