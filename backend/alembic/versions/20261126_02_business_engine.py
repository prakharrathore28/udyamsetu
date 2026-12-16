"""Add the business catalog, saved ideas, and financial records.

Revision ID: 20261126_02
Revises: 20261126_01
Create Date: 2026-11-26
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261126_02"
down_revision: Union[str, None] = "20261126_01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "business_categories",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_business_categories_slug", "business_categories", ["slug"], unique=True)

    op.create_table(
        "business_ideas",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("category_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("target_customer", sa.String(length=500), nullable=False),
        sa.Column("required_skills", sa.JSON(), nullable=False),
        sa.Column("difficulty_level", sa.String(length=20), nullable=False),
        sa.Column("rural_suitability", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("urban_suitability", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("minimum_investment", sa.Numeric(14, 2), nullable=False),
        sa.Column("maximum_investment", sa.Numeric(14, 2), nullable=False),
        sa.Column("equipment_requirements", sa.JSON(), nullable=False),
        sa.Column("raw_material_requirements", sa.JSON(), nullable=False),
        sa.Column("expected_monthly_revenue_min", sa.Numeric(14, 2), nullable=False),
        sa.Column("expected_monthly_revenue_max", sa.Numeric(14, 2), nullable=False),
        sa.Column("expected_monthly_expenses_min", sa.Numeric(14, 2), nullable=False),
        sa.Column("expected_monthly_expenses_max", sa.Numeric(14, 2), nullable=False),
        sa.Column("expected_monthly_profit_min", sa.Numeric(14, 2), nullable=False),
        sa.Column("expected_monthly_profit_max", sa.Numeric(14, 2), nullable=False),
        sa.Column("required_space_sqm", sa.Numeric(12, 2), nullable=True),
        sa.Column("workers_min", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("workers_max", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("risk_level", sa.String(length=10), nullable=False),
        sa.Column("scalability", sa.String(length=20), nullable=False),
        sa.Column("seasonal_dependency", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "minimum_investment >= 0 AND maximum_investment >= minimum_investment",
            name="ck_business_ideas_investment_range",
        ),
        sa.CheckConstraint(
            "expected_monthly_revenue_min >= 0 AND expected_monthly_revenue_max >= expected_monthly_revenue_min",
            name="ck_business_ideas_revenue_range",
        ),
        sa.CheckConstraint(
            "expected_monthly_expenses_min >= 0 AND expected_monthly_expenses_max >= expected_monthly_expenses_min",
            name="ck_business_ideas_expense_range",
        ),
        sa.CheckConstraint(
            "expected_monthly_profit_min <= expected_monthly_profit_max",
            name="ck_business_ideas_profit_range",
        ),
        sa.CheckConstraint("risk_level IN ('low', 'medium', 'high')", name="ck_business_ideas_risk_level"),
        sa.CheckConstraint(
            "difficulty_level IN ('beginner', 'intermediate', 'advanced')",
            name="ck_business_ideas_difficulty_level",
        ),
        sa.CheckConstraint("workers_min >= 0 AND workers_max >= workers_min", name="ck_business_ideas_workers_range"),
        sa.CheckConstraint(
            "required_space_sqm IS NULL OR required_space_sqm >= 0",
            name="ck_business_ideas_required_space",
        ),
        sa.ForeignKeyConstraint(["category_id"], ["business_categories.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_business_ideas_slug", "business_ideas", ["slug"], unique=True)
    op.create_index("ix_business_ideas_category_id", "business_ideas", ["category_id"], unique=False)
    op.create_index("ix_business_ideas_category_active", "business_ideas", ["category_id", "is_active"], unique=False)

    op.create_table(
        "saved_businesses",
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("business_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["business_id"], ["business_ideas.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "business_id"),
    )
    op.create_index("ix_saved_businesses_business_id", "saved_businesses", ["business_id"], unique=False)

    op.create_table(
        "financial_records",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("business_idea_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("record_type", sa.String(length=20), nullable=False),
        sa.Column("inputs", sa.JSON(), nullable=False),
        sa.Column("results", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "record_type IN ('investment', 'profit', 'emi', 'break_even')",
            name="ck_financial_records_type",
        ),
        sa.ForeignKeyConstraint(["business_idea_id"], ["business_ideas.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_financial_records_user_created", "financial_records", ["user_id", "created_at"], unique=False)
    op.create_index("ix_financial_records_business_idea", "financial_records", ["business_idea_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_financial_records_business_idea", table_name="financial_records")
    op.drop_index("ix_financial_records_user_created", table_name="financial_records")
    op.drop_table("financial_records")
    op.drop_index("ix_saved_businesses_business_id", table_name="saved_businesses")
    op.drop_table("saved_businesses")
    op.drop_index("ix_business_ideas_category_active", table_name="business_ideas")
    op.drop_index("ix_business_ideas_category_id", table_name="business_ideas")
    op.drop_index("ix_business_ideas_slug", table_name="business_ideas")
    op.drop_table("business_ideas")
    op.drop_index("ix_business_categories_slug", table_name="business_categories")
    op.drop_table("business_categories")
