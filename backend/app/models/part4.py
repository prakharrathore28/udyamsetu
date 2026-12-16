import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, JSON, Numeric, String, Text, Uuid, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class GovernmentScheme(Base):
    __tablename__ = "government_schemes"
    __table_args__ = (
        CheckConstraint(
            "verification_status IN ('verified', 'requires_verification')",
            name="ck_government_schemes_verification_status",
        ),
        Index("ix_government_schemes_active_name", "is_active", "name"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(80), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    target_beneficiaries: Mapped[str] = mapped_column(Text, nullable=False)
    eligibility_summary: Mapped[str] = mapped_column(Text, nullable=False)
    financial_assistance: Mapped[str] = mapped_column(Text, nullable=False)
    benefits: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    required_documents: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    document_checklist_status: Mapped[str] = mapped_column(String(240), nullable=False)
    application_process: Mapped[str] = mapped_column(Text, nullable=False)
    official_source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), nullable=False)
    status_note: Mapped[str] = mapped_column(Text, nullable=False)
    last_verified_at: Mapped[date] = mapped_column(Date, nullable=False)
    business_tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    beneficiary_tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    states: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    # Only source-backed rules are evaluated. Existing schemes migrate with no
    # structured rules and remain UNKNOWN until a reviewer adds official criteria.
    eligibility_rules: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    eligibility_rules_complete: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class MarketEvidence(Base):
    """Source-attributed aggregate market observations; no invented records are seeded."""

    __tablename__ = "market_evidence"
    __table_args__ = (
        CheckConstraint("geography_level IN ('state', 'district', 'subdistrict', 'village')", name="ck_market_evidence_geography_level"),
        CheckConstraint("evidence_type IN ('population', 'competitor_count', 'demand_indicator', 'price_observation')", name="ck_market_evidence_type"),
        CheckConstraint("verification_status IN ('verified', 'unverified')", name="ck_market_evidence_verification_status"),
        CheckConstraint("value IS NULL OR value >= 0", name="ck_market_evidence_value_nonnegative"),
        Index("ix_market_evidence_geography", "state", "district", "subdistrict", "village"),
        Index("ix_market_evidence_category_type", "category_slug", "evidence_type"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    geography_level: Mapped[str] = mapped_column(String(20), nullable=False)
    geography_name: Mapped[str] = mapped_column(String(160), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    district: Mapped[str | None] = mapped_column(String(120), nullable=True)
    subdistrict: Mapped[str | None] = mapped_column(String(120), nullable=True)
    village: Mapped[str | None] = mapped_column(String(160), nullable=True)
    category_slug: Mapped[str | None] = mapped_column(String(80), nullable=True)
    evidence_type: Mapped[str] = mapped_column(String(32), nullable=False)
    value: Mapped[float | None] = mapped_column(Numeric(16, 2), nullable=True)
    unit: Mapped[str] = mapped_column(String(40), nullable=False)
    source_name: Mapped[str] = mapped_column(String(180), nullable=False)
    source_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    source_reference_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    verified_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False, default="unverified", server_default=text("'unverified'"))
    methodology: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class BusinessPlan(Base):
    __tablename__ = "business_plans"
    __table_args__ = (
        CheckConstraint("language IN ('en', 'hi', 'ur', 'mr')", name="ck_business_plans_language"),
        Index("ix_business_plans_user_updated", "user_id", "updated_at"),
        Index("ix_business_plans_business_idea", "business_idea_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    business_idea_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("business_ideas.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    language: Mapped[str] = mapped_column(String(2), nullable=False)
    plan_data: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="business_plans")
    business_idea: Mapped["BusinessIdea | None"] = relationship()
