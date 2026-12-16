from uuid import UUID

import pytest
from sqlalchemy import func, select

from app.models.business import BusinessCategory, BusinessIdea, FinancialRecord, SavedBusiness
from app.models.user import User
from app.services.business_seed import seed_business_catalog

PASSWORD = "RuralTest9!"


def seed(db_session_factory):
    with db_session_factory() as db:
        return seed_business_catalog(db)


def business_id(db_session_factory, slug="dairy-farming") -> UUID:
    with db_session_factory() as db:
        idea = db.scalar(select(BusinessIdea).where(BusinessIdea.slug == slug))
        assert idea is not None
        return idea.id


def create_authenticated_user(client, email):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": email,
            "phone_number": "+91 98765 43210",
            "password": PASSWORD,
            "preferred_language": "en",
        },
    )
    assert registration.status_code == 201
    login = client.post("/api/v1/auth/login", data={"username": email, "password": PASSWORD})
    assert login.status_code == 200
    return UUID(registration.json()["data"]["id"]), {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }


def test_seeded_catalog_is_idempotent_and_contains_at_least_twenty_ideas(client, db_session_factory):
    assert seed(db_session_factory) == (13, 22)
    assert seed(db_session_factory) == (13, 22)
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(BusinessCategory)) == 13
        assert db.scalar(select(func.count()).select_from(BusinessIdea)) == 22
        assert db.scalar(select(func.count()).select_from(BusinessIdea).where(BusinessIdea.is_active.is_(True))) == 22


def test_business_catalog_supports_search_category_investment_and_pagination(client, db_session_factory):
    seed(db_session_factory)
    all_ideas = client.get("/api/v1/businesses?limit=5&offset=0")
    assert all_ideas.status_code == 200
    assert all_ideas.json()["data"]["total"] == 22
    assert len(all_ideas.json()["data"]["items"]) == 5
    assert "Indicative INR estimates" in all_ideas.text

    agriculture = client.get("/api/v1/businesses?category=agriculture")
    assert agriculture.status_code == 200
    assert all(item["category"]["slug"] == "agriculture" for item in agriculture.json()["data"]["items"])

    searched = client.get("/api/v1/businesses?search=mushroom")
    assert [item["slug"] for item in searched.json()["data"]["items"]] == ["mushroom-farming"]
    investment_filtered = client.get("/api/v1/businesses?min_investment=500000&max_investment=600000")
    assert investment_filtered.status_code == 200
    assert investment_filtered.json()["data"]["total"] > 0
    assert client.get("/api/v1/businesses?min_investment=100&max_investment=50").status_code == 422


def test_categories_and_business_detail_are_available(client, db_session_factory):
    seed(db_session_factory)
    categories = client.get("/api/v1/business-categories")
    assert categories.status_code == 200
    assert len(categories.json()["data"]) == 13
    idea_id = business_id(db_session_factory)
    detail = client.get(f"/api/v1/businesses/{idea_id}")
    assert detail.status_code == 200
    assert detail.json()["data"]["slug"] == "dairy-farming"
    assert detail.json()["data"]["minimum_investment"] == 200000


def test_feasibility_score_is_explainable_and_bounded(client, db_session_factory):
    seed(db_session_factory)
    idea_id = business_id(db_session_factory)
    response = client.post(
        "/api/v1/businesses/feasibility",
        json={
            "business_idea_id": str(idea_id),
            "investment_budget": 500000,
            "environment": "rural",
            "available_space_sqm": 60,
            "skills": ["animal care", "basic bookkeeping"],
            "interests": ["dairy"],
            "risk_tolerance": "high",
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert 0 <= data["feasibility_score"] <= 100
    assert sum(data["score_breakdown"].values()) == data["feasibility_score"]
    assert data["feasibility_category"] == "Highly Suitable"
    assert data["strengths"]
    assert "not guaranteed" in data["recommendation_explanation"]
    assert data["market_evidence_status"] == "unavailable"
    assert data["market_evidence"] == []
    assert "not verified" in data["market_evidence_notice"]
    assert "sample geography" in data["business_idea"]["financial_estimate_basis"]
    assert data["business_idea"]["financial_estimates_verified"] is False


def test_recommendations_require_auth_and_are_ranked_deterministically(client, db_session_factory):
    seed(db_session_factory)
    payload = {
        "investment_budget": 300000,
        "environment": "rural",
        "available_space_sqm": 50,
        "skills": ["animal care", "crop planning"],
        "interests": ["dairy", "agriculture"],
        "risk_tolerance": "medium",
        "limit": 6,
    }
    assert client.post("/api/v1/businesses/recommendations", json=payload).status_code == 401
    _, headers = create_authenticated_user(client, "recommendations@example.in")
    first = client.post("/api/v1/businesses/recommendations", json=payload, headers=headers)
    second = client.post("/api/v1/businesses/recommendations", json=payload, headers=headers)
    assert first.status_code == second.status_code == 200
    data = first.json()["data"]
    scores = [item["recommendation_score"] for item in data["items"]]
    assert len(scores) == 6
    assert scores == sorted(scores, reverse=True)
    assert data["items"] == second.json()["data"]["items"]
    assert sum(data["weights"].values()) == 100
    assert data["scoring_method"].startswith("Deterministic")
    assert all(item["suitability_explanation"] for item in data["items"])
    assert all(item["market_evidence_status"] == "unavailable" for item in data["items"])
    assert all(item["market_evidence"] == [] for item in data["items"])
    assert all("Local demand, population, competitor counts" in item["suitability_explanation"] for item in data["items"])


def test_saved_businesses_are_private_and_duplicate_saves_are_blocked(client, db_session_factory):
    seed(db_session_factory)
    idea_id = business_id(db_session_factory)
    owner_id, owner_headers = create_authenticated_user(client, "owner@example.in")
    other_id, other_headers = create_authenticated_user(client, "other@example.in")

    assert client.get("/api/v1/businesses/saved").status_code == 401
    saved = client.post("/api/v1/businesses/saved", json={"business_id": str(idea_id)}, headers=owner_headers)
    assert saved.status_code == 201
    assert saved.json()["data"]["business"]["id"] == str(idea_id)
    assert client.post(
        "/api/v1/businesses/saved", json={"business_id": str(idea_id)}, headers=owner_headers
    ).status_code == 409

    owner_list = client.get("/api/v1/businesses/saved", headers=owner_headers)
    other_list = client.get("/api/v1/businesses/saved", headers=other_headers)
    assert [item["business"]["id"] for item in owner_list.json()["data"]["items"]] == [str(idea_id)]
    assert other_list.json()["data"]["items"] == []
    assert client.delete(f"/api/v1/businesses/saved/{idea_id}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/v1/businesses/saved/{idea_id}", headers=owner_headers).status_code == 200

    with db_session_factory() as db:
        assert db.get(User, owner_id) is not None
        assert db.get(User, other_id) is not None
        assert db.get(SavedBusiness, (owner_id, idea_id)) is None


def test_authenticated_calculation_is_associated_with_owner_and_idea(client, db_session_factory):
    seed(db_session_factory)
    idea_id = business_id(db_session_factory)
    user_id, headers = create_authenticated_user(client, "finance@example.in")
    response = client.post(
        "/api/v1/calculators/investment",
        json={"equipment_cost": 10000, "working_capital": 5000, "business_idea_id": str(idea_id), "save_history": True},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["data"]["total_estimated_investment"] == 15000
    with db_session_factory() as db:
        record = db.scalar(select(FinancialRecord).where(FinancialRecord.user_id == user_id))
        assert record is not None
        assert record.business_idea_id == idea_id
        assert record.record_type == "investment"

