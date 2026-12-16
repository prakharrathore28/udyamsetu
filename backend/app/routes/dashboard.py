"""Read-only, account-scoped dashboard summaries."""
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.auth import CurrentUser
from app.models.business import BusinessIdea, FinancialRecord, SavedBusiness
from app.models.part4 import BusinessPlan

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

PLAN_SECTIONS = (
    "business_overview", "target_customers", "market_opportunity",
    "products_services", "operational_plan", "implementation_roadmap",
)


def utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def plan_summary(plan: BusinessPlan) -> dict:
    data = plan.plan_data if isinstance(plan.plan_data, dict) else {}
    return {
        "id": str(plan.id), "title": plan.title,
        "created_at": utc(plan.created_at), "updated_at": utc(plan.updated_at),
        "sections_recorded": sum(bool(data.get(key)) for key in PLAN_SECTIONS),
        "sections_total": len(PLAN_SECTIONS),
    }


def financial_amounts(plan: BusinessPlan | None) -> dict | None:
    if plan is None:
        return None
    data = plan.plan_data if isinstance(plan.plan_data, dict) else {}
    result = {"plan_title": plan.title}
    for key in ("required_investment", "estimated_monthly_revenue",
                "estimated_monthly_expenses", "estimated_monthly_profit"):
        value = data.get(key)
        result[key] = value.get("amount") if isinstance(value, dict) else None
    return result


@router.get("/summary")
def dashboard_summary(user: CurrentUser, db: Session = Depends(get_db)) -> dict:
    """Return only the authenticated account's persisted records."""
    try:
        counts = {
            "saved_businesses": db.scalar(select(func.count()).select_from(SavedBusiness).where(SavedBusiness.user_id == user.id)),
            "business_plans": db.scalar(select(func.count()).select_from(BusinessPlan).where(BusinessPlan.user_id == user.id)),
            "financial_records": db.scalar(select(func.count()).select_from(FinancialRecord).where(FinancialRecord.user_id == user.id)),
        }
        created = db.scalars(select(BusinessPlan).where(BusinessPlan.user_id == user.id)
                             .order_by(BusinessPlan.created_at.desc(), BusinessPlan.id.desc()).limit(8)).all()
        updated = db.scalars(select(BusinessPlan).where(BusinessPlan.user_id == user.id,
                                BusinessPlan.updated_at > BusinessPlan.created_at)
                             .order_by(BusinessPlan.updated_at.desc(), BusinessPlan.id.desc()).limit(8)).all()
        calculations = db.execute(select(FinancialRecord.id, FinancialRecord.record_type, FinancialRecord.created_at)
                                  .where(FinancialRecord.user_id == user.id)
                                  .order_by(FinancialRecord.created_at.desc(), FinancialRecord.id.desc()).limit(8)).all()
        saved = db.execute(select(SavedBusiness, BusinessIdea.name).join(
            BusinessIdea, BusinessIdea.id == SavedBusiness.business_id
        ).where(SavedBusiness.user_id == user.id)
          .order_by(SavedBusiness.created_at.desc(), SavedBusiness.business_id.desc()).limit(8)).all()
        events = []
        for plan in created:
            events.append({"kind": "plan_created", "title": plan.title, "at": utc(plan.created_at), "id": str(plan.id)})
        for plan in updated:
            if utc(plan.updated_at) > utc(plan.created_at):
                events.append({"kind": "plan_updated", "title": plan.title, "at": utc(plan.updated_at), "id": str(plan.id)})
        for record in calculations:
            events.append({"kind": "calculation_saved", "title": record.record_type, "at": utc(record.created_at), "id": str(record.id)})
        for record, name in saved:
            events.append({"kind": "business_saved", "title": name, "at": utc(record.created_at), "id": str(record.business_id)})
        events.sort(key=lambda event: event["at"], reverse=True)
        latest = max([*created[:1], *updated[:1]], key=lambda plan: utc(plan.updated_at), default=None)
        return {"success": True, "data": {
            "counts": counts,
            "recent_plans": [plan_summary(plan) for plan in created[:5]],
            "updated_plans": [plan_summary(plan) for plan in updated[:5]],
            "recent_calculations": [{"id": str(record.id), "record_type": record.record_type,
                                     "created_at": utc(record.created_at)} for record in calculations[:5]],
            "activity": events[:8],
            "latest_plan_financials": financial_amounts(latest),
        }}
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Dashboard data is temporarily unavailable") from exc

