"""Read-only access to attributable market observations, with no synthetic fallback."""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.part4 import MarketEvidence


def list_market_evidence(
    db: Session,
    *,
    state: str,
    district: str | None = None,
    village: str | None = None,
    category_slug: str | None = None,
    limit: int = 100,
) -> list[MarketEvidence]:
    statement = select(MarketEvidence).where(func.lower(MarketEvidence.state) == state.strip().lower())
    if district:
        statement = statement.where(func.lower(MarketEvidence.district) == district.strip().lower())
    if village:
        statement = statement.where(func.lower(MarketEvidence.village) == village.strip().lower())
    if category_slug:
        statement = statement.where(
            or_(MarketEvidence.category_slug == category_slug, MarketEvidence.category_slug.is_(None))
        )
    return list(db.scalars(statement.order_by(MarketEvidence.collected_at.desc()).limit(limit)).all())
