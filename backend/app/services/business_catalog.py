from decimal import Decimal
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.business import BusinessCategory, BusinessIdea


def list_categories(db: Session) -> list[BusinessCategory]:
    statement = select(BusinessCategory).where(BusinessCategory.is_active.is_(True)).order_by(BusinessCategory.name)
    return list(db.scalars(statement).all())


def list_business_ideas(
    db: Session,
    *,
    category_slug: str | None,
    minimum_budget: Decimal | None,
    maximum_budget: Decimal | None,
    search: str | None,
    limit: int,
    offset: int,
) -> tuple[list[BusinessIdea], int]:
    filters = [BusinessIdea.is_active.is_(True)]
    if category_slug:
        filters.append(BusinessCategory.slug == category_slug)
    if minimum_budget is not None:
        filters.append(BusinessIdea.maximum_investment >= minimum_budget)
    if maximum_budget is not None:
        filters.append(BusinessIdea.minimum_investment <= maximum_budget)
    if search:
        term = f"%{search.strip()}%"
        filters.append(or_(BusinessIdea.name.ilike(term), BusinessIdea.description.ilike(term)))

    statement = (
        select(BusinessIdea)
        .join(BusinessIdea.category)
        .options(selectinload(BusinessIdea.category))
        .where(*filters)
        .order_by(BusinessIdea.name, BusinessIdea.slug)
    )
    total = len(db.scalars(statement).all())
    items = list(db.scalars(statement.limit(limit).offset(offset)).all())
    return items, total


def get_business_idea(db: Session, business_id: UUID) -> BusinessIdea | None:
    statement = (
        select(BusinessIdea)
        .options(selectinload(BusinessIdea.category))
        .where(BusinessIdea.id == business_id, BusinessIdea.is_active.is_(True))
    )
    return db.scalar(statement)


def get_business_by_slug(db: Session, slug: str) -> BusinessIdea | None:
    statement = (
        select(BusinessIdea)
        .options(selectinload(BusinessIdea.category))
        .where(BusinessIdea.slug == slug, BusinessIdea.is_active.is_(True))
    )
    return db.scalar(statement)


def all_active_business_ideas(db: Session) -> list[BusinessIdea]:
    statement = (
        select(BusinessIdea)
        .options(selectinload(BusinessIdea.category))
        .where(BusinessIdea.is_active.is_(True))
        .order_by(BusinessIdea.slug)
    )
    return list(db.scalars(statement).all())
