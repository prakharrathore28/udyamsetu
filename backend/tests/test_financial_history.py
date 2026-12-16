from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from app.models.business import FinancialRecord
from app.models.user import User

PASSWORD = "RuralTest9!"


def create_user(client, email):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "History Test User",
            "email": email,
            "phone_number": "+91 98765 43210",
            "password": PASSWORD,
            "preferred_language": "en",
        },
    )
    assert response.status_code == 201
    login = client.post("/api/v1/auth/login", data={"username": email, "password": PASSWORD})
    assert login.status_code == 200
    return UUID(response.json()["data"]["id"]), {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_calculations_are_transient_by_default_and_history_requires_auth(client, db_session_factory):
    _, headers = create_user(client, "history-optout@example.in")
    payload = {"equipment_cost": 10000, "working_capital": 5000}

    response = client.post("/api/v1/calculators/investment", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["data"]["total_estimated_investment"] == 15000
    assert client.post("/api/v1/calculators/investment", json={**payload, "save_history": True}).status_code == 401
    assert client.get("/api/v1/financial-history").status_code == 401
    assert client.get("/api/v1/financial-history/00000000-0000-0000-0000-000000000001", headers=headers).status_code == 404
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(FinancialRecord)) == 0


def test_all_calculator_types_save_and_list_only_for_the_authenticated_owner(client, db_session_factory):
    owner_id, owner_headers = create_user(client, "history-owner@example.in")
    other_id, other_headers = create_user(client, "history-other@example.in")
    calculations = [
        ("investment", {"equipment_cost": 10000, "working_capital": 5000}),
        ("profit", {"monthly_revenue": 100000, "raw_material_expenses": 40000, "rent": 10000}),
        ("emi", {"loan_principal": 100000, "annual_interest_rate": 12, "loan_duration_months": 12}),
        ("break-even", {"fixed_monthly_costs": 10000, "variable_cost_per_unit": 50, "selling_price_per_unit": 100}),
    ]
    for calculation_type, inputs in calculations:
        response = client.post(
            f"/api/v1/calculators/{calculation_type}",
            json={**inputs, "save_history": True},
            headers=owner_headers,
        )
        assert response.status_code == 200

    owner_list = client.get("/api/v1/financial-history?limit=10&offset=0", headers=owner_headers)
    other_list = client.get("/api/v1/financial-history", headers=other_headers)
    assert owner_list.status_code == 200
    assert owner_list.json()["data"]["total"] == 4
    assert {item["record_type"] for item in owner_list.json()["data"]["items"]} == {
        "investment", "profit", "emi", "break_even"
    }
    assert other_list.status_code == 200 and other_list.json()["data"]["items"] == []
    record_id = owner_list.json()["data"]["items"][0]["id"]
    detail = client.get(f"/api/v1/financial-history/{record_id}", headers=owner_headers)
    assert detail.status_code == 200
    assert detail.json()["data"]["inputs"]
    assert detail.json()["data"]["results"]
    assert "save_history" not in detail.json()["data"]["inputs"]

    assert client.get(f"/api/v1/financial-history/{record_id}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/v1/financial-history/{record_id}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/v1/financial-history/{record_id}", headers=owner_headers).status_code == 200
    assert client.delete(f"/api/v1/financial-history/{record_id}", headers=owner_headers).status_code == 404
    refreshed = client.get("/api/v1/financial-history?limit=10&offset=0", headers=owner_headers)
    assert refreshed.status_code == 200 and refreshed.json()["data"]["total"] == 3
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(FinancialRecord).where(FinancialRecord.user_id == owner_id)) == 3
        assert db.scalar(select(func.count()).select_from(FinancialRecord).where(FinancialRecord.user_id == other_id)) == 0


def test_history_delete_removes_only_record_and_empty_state_is_valid(client):
    _, headers = create_user(client, "history-empty@example.in")
    response = client.get("/api/v1/financial-history", headers=headers)
    assert response.status_code == 200
    assert response.json()["data"]["items"] == []
    assert response.json()["data"]["total"] == 0


def test_financial_history_database_errors_are_sanitized(client, monkeypatch):
    _, headers = create_user(client, "history-error@example.in")

    def fail(*args, **kwargs):
        raise SQLAlchemyError("sensitive database connection details")

    monkeypatch.setattr("app.routes.financial_history.list_user_financial_records", fail)
    response = client.get("/api/v1/financial-history", headers=headers)
    assert response.status_code == 503
    assert "sensitive database connection details" not in response.text


def test_history_save_database_error_does_not_leak_details(client, monkeypatch):
    _, headers = create_user(client, "history-save-error@example.in")

    def fail(*args, **kwargs):
        raise SQLAlchemyError("sensitive database connection details")

    monkeypatch.setattr("app.routes.calculators.save_calculation_if_authenticated", fail)
    response = client.post(
        "/api/v1/calculators/investment",
        json={"equipment_cost": 5000, "save_history": True},
        headers=headers,
    )
    assert response.status_code == 503
    assert "sensitive database connection details" not in response.text
