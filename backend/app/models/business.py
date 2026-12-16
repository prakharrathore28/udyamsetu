import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.user import User


class BusinessCategory(Base):
    __tablename__ = "business_categories"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(80), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    business_ideas: Mapped[list["BusinessIdea"]] = relationship(back_populates="category")


class BusinessIdea(Base):
    __tablename__ = "business_ideas"
    __table_args__ = (
        CheckConstraint(
            "minimum_investment >= 0 AND maximum_investment >= minimum_investment",
            name="ck_business_ideas_investment_range",
        ),
        CheckConstraint(
            "expected_monthly_revenue_min >= 0 AND expected_monthly_revenue_max >= expected_monthly_revenue_min",
            name="ck_business_ideas_revenue_range",
        ),
        CheckConstraint(
            "expected_monthly_expenses_min >= 0 AND expected_monthly_expenses_max >= expected_monthly_expenses_min",
            name="ck_business_ideas_expense_range",
        ),
        CheckConstraint(
            "expected_monthly_profit_min <= expected_monthly_profit_max",
            name="ck_business_ideas_profit_range",
        ),
        CheckConstraint(
            "risk_level IN ('low', 'medium', 'high')",
            name="ck_business_ideas_risk_level",
        ),
        CheckConstraint(
            "difficulty_level IN ('beginner', 'intermediate', 'advanced')",
            name="ck_business_ideas_difficulty_level",
        ),
        CheckConstraint(
            "workers_min >= 0 AND workers_max >= workers_min",
            name="ck_business_ideas_workers_range",
        ),
        CheckConstraint(
            "required_space_sqm IS NULL OR required_space_sqm >= 0",
            name="ck_business_ideas_required_space",
        ),
        Index("ix_business_ideas_category_active", "category_id", "is_active"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("business_categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    target_customer: Mapped[str] = mapped_column(String(500), nullable=False)
    required_skills: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    difficulty_level: Mapped[str] = mapped_column(String(20), nullable=False)
    rural_suitability: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("true"))
    urban_suitability: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    minimum_investment: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    maximum_investment: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    equipment_requirements: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    raw_material_requirements: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    expected_monthly_revenue_min: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    expected_monthly_revenue_max: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    expected_monthly_expenses_min: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    expected_monthly_expenses_max: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    expected_monthly_profit_min: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    expected_monthly_profit_max: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    required_space_sqm: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    workers_min: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default=text("1"))
    workers_max: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default=text("1"))
    risk_level: Mapped[str] = mapped_column(String(10), nullable=False)
    scalability: Mapped[str] = mapped_column(String(20), nullable=False)
    seasonal_dependency: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    category: Mapped[BusinessCategory] = relationship(back_populates="business_ideas")
    saved_by: Mapped[list["SavedBusiness"]] = relationship(back_populates="business_idea")
    financial_records: Mapped[list["FinancialRecord"]] = relationship(back_populates="business_idea")


class SavedBusiness(Base):
    __tablename__ = "saved_businesses"
    __table_args__ = (Index("ix_saved_businesses_business_id", "business_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    business_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("business_ideas.id", ondelete="CASCADE"), primary_key=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="saved_business_ideas")
    business_idea: Mapped[BusinessIdea] = relationship(back_populates="saved_by")


class FinancialRecord(Base):
    __tablename__ = "financial_records"
    __table_args__ = (
        CheckConstraint(
            "record_type IN ('investment', 'profit', 'emi', 'break_even')",
            name="ck_financial_records_type",
        ),
        Index("ix_financial_records_user_created", "user_id", "created_at"),
        Index("ix_financial_records_business_idea", "business_idea_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    business_idea_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("business_ideas.id", ondelete="SET NULL"), nullable=True
    )
    record_type: Mapped[str] = mapped_column(String(20), nullable=False)
    inputs: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    results: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user: Mapped["User | None"] = relationship(back_populates="financial_records")
    business_idea: Mapped[BusinessIdea | None] = relationship(back_populates="financial_records")
