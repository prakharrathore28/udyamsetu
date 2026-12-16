from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError

from app.models.business import BusinessCategory, BusinessIdea, FinancialRecord, SavedBusiness
from app.models.part4 import BusinessPlan
from tests.test_financial_history import create_user


def test_dashboard_summary_is_authenticated_and_scoped(client, db_session_factory):
    owner, owner_headers = create_user(client, "dashboard-owner@example.in")
    other, other_headers = create_user(client, "dashboard-other@example.in")
    assert client.get("/api/v1/dashboard/summary").status_code == 401
    empty = client.get("/api/v1/dashboard/summary", headers=other_headers)
    assert empty.status_code == 200
    assert empty.json()["data"]["counts"] == {"saved_businesses": 0, "business_plans": 0, "financial_records": 0}
    assert empty.json()["data"]["activity"] == []

    now = datetime.now(UTC)
    with db_session_factory() as db:
        category = BusinessCategory(slug="test", name="Test")
        db.add(category)
        db.flush()
        idea = BusinessIdea(
            slug="test-idea", name="Test idea", category_id=category.id, description="Test",
            target_customer="Test", difficulty_level="beginner", minimum_investment=1, maximum_investment=2,
            expected_monthly_revenue_min=1, expected_monthly_revenue_max=2,
            expected_monthly_expenses_min=1, expected_monthly_expenses_max=2,
            expected_monthly_profit_min=0, expected_monthly_profit_max=1, risk_level="low", scalability="low",
        )
        db.add(idea)
        db.flush()
        db.add(SavedBusiness(user_id=owner, business_id=idea.id, created_at=now))
        db.add(BusinessPlan(user_id=owner, title="Owner plan", language="en",
                            plan_data={"business_overview": "Recorded", "required_investment": {"amount": 120000}},
                            created_at=now-timedelta(days=2), updated_at=now-timedelta(days=1)))
        db.add(BusinessPlan(user_id=other, title="Private other plan", language="en",
                            plan_data={}, created_at=now, updated_at=now))
        db.add(FinancialRecord(user_id=owner, record_type="investment", inputs={"private": 1},
                               results={"private": 2}, created_at=now))
        db.add(FinancialRecord(user_id=other, record_type="emi", inputs={}, results={}, created_at=now))
        db.commit()
    response = client.get("/api/v1/dashboard/summary", headers=owner_headers)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["counts"] == {"saved_businesses": 1, "business_plans": 1, "financial_records": 1}
    assert data["recent_plans"][0]["title"] == "Owner plan"
    assert data["updated_plans"][0]["sections_recorded"] == 1
    assert data["latest_plan_financials"]["required_investment"] == 120000
    assert data["latest_plan_financials"]["estimated_monthly_profit"] is None
    assert {e["kind"] for e in data["activity"]} == {"plan_created", "plan_updated", "calculation_saved", "business_saved"}
    assert "Private other plan" not in response.text and '"private"' not in response.text
    other_data = client.get("/api/v1/dashboard/summary", headers=other_headers).json()["data"]
    assert other_data["counts"] == {"saved_businesses": 0, "business_plans": 1, "financial_records": 1}
    assert other_data["recent_plans"][0]["title"] == "Private other plan"


def test_dashboard_database_error_is_sanitized(client, monkeypatch):
    _, headers = create_user(client, "dashboard-failure@example.in")
    def fail(*args, **kwargs):
        raise SQLAlchemyError("private database detail")
    monkeypatch.setattr("app.routes.dashboard.select", fail)
    response = client.get("/api/v1/dashboard/summary", headers=headers)
    assert response.status_code == 503
    assert "private database detail" not in response.text

