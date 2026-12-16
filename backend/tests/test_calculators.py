from sqlalchemy import func, select

from app.models.business import FinancialRecord


def test_startup_investment_returns_itemized_total(client):
    response = client.post(
        "/api/v1/calculators/investment",
        json={
            "equipment_cost": 10000,
            "setup_cost": 5000,
            "initial_inventory": 2000,
            "license_and_registration_cost": 1000,
            "working_capital": 3000,
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total_estimated_investment"] == 21000
    assert data["equipment_cost"] == 10000
    assert data["currency"] == "INR"
    assert "not guaranteed" in data["estimate_notice"]


def test_profit_calculator_returns_full_expense_breakdown(client):
    response = client.post(
        "/api/v1/calculators/profit",
        json={
            "monthly_revenue": 100000,
            "raw_material_expenses": 40000,
            "rent": 10000,
            "electricity": 5000,
            "salaries": 12000,
            "transportation": 3000,
            "other_expenses": 5000,
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total_monthly_expenses"] == 75000
    assert data["estimated_net_monthly_profit"] == 25000


def test_emi_calculator_handles_zero_and_positive_interest(client):
    zero_rate = client.post(
        "/api/v1/calculators/emi",
        json={"loan_principal": 120000, "annual_interest_rate": 0, "loan_duration_months": 12},
    )
    assert zero_rate.status_code == 200
    assert zero_rate.json()["data"] == {
        "monthly_emi": 10000,
        "total_repayment": 120000,
        "total_interest": 0,
        "currency": "INR",
        "estimate_notice": zero_rate.json()["data"]["estimate_notice"],
    }

    standard = client.post(
        "/api/v1/calculators/emi",
        json={"loan_principal": 100000, "annual_interest_rate": 12, "loan_duration_months": 12},
    )
    assert standard.status_code == 200
    assert standard.json()["data"]["monthly_emi"] == 8884.88
    assert standard.json()["data"]["total_interest"] > 0


def test_break_even_returns_contribution_units_and_revenue(client):
    response = client.post(
        "/api/v1/calculators/break-even",
        json={"fixed_monthly_costs": 10000, "variable_cost_per_unit": 50, "selling_price_per_unit": 100},
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["contribution_per_unit"] == 50
    assert data["exact_break_even_units"] == 200
    assert data["break_even_units"] == 200
    assert data["break_even_revenue"] == 20000


def test_calculators_reject_negative_values_and_nonpositive_contribution(client):
    assert client.post("/api/v1/calculators/investment", json={"equipment_cost": -1}).status_code == 422
    assert client.post(
        "/api/v1/calculators/emi",
        json={"loan_principal": -10, "annual_interest_rate": 4, "loan_duration_months": 12},
    ).status_code == 422
    assert client.post(
        "/api/v1/calculators/emi",
        json={"loan_principal": 10000, "annual_interest_rate": -1, "loan_duration_months": 12},
    ).status_code == 422
    for price, variable in ((50, 50), (40, 50)):
        response = client.post(
            "/api/v1/calculators/break-even",
            json={"fixed_monthly_costs": 1000, "variable_cost_per_unit": variable, "selling_price_per_unit": price},
        )
        assert response.status_code == 422


def test_public_calculations_are_not_persisted_to_any_user(client, db_session_factory):
    assert client.post("/api/v1/calculators/investment", json={"equipment_cost": 1000}).status_code == 200
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(FinancialRecord)) == 0
