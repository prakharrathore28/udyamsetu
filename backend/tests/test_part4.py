import json
from uuid import UUID

import pytest
from sqlalchemy import func, select

from app.dependencies.ai import get_ai_provider
from app.models.business import BusinessIdea
from datetime import date

from app.models.part4 import BusinessPlan, GovernmentScheme, MarketEvidence
from app.schemas.part4 import BusinessPlanContent, GovernmentSchemeRead
from app.services.ai.provider import (
    AIProviderConfigurationError,
    AIProviderInvalidResponse,
    AIProviderModelNotFound,
    AIProviderNetworkError,
    AIProviderRateLimited,
    AIProviderTimeout,
    AIProviderUnavailable,
)
from app.services.business_seed import seed_business_catalog
from app.services.government_schemes import seed_government_schemes
from app.main import app

PASSWORD = "StrongPass9!"


class FakeProvider:
    def __init__(self, result="I can help you compare practical next steps.", error=None):
        self.result = result
        self.error = error
        self.calls = []

    def generate(self, *, system_instruction, user_prompt, json_response=False):
        self.calls.append({"system_instruction": system_instruction, "user_prompt": user_prompt,
                           "json_response": json_response})
        if self.error:
            raise self.error
        return self.result


NARRATIVE = {
    "business_overview": "A small local enterprise serving nearby households and shops.",
    "target_customers": "Households and small retailers in the nearby area.",
    "market_opportunity": "Speak with local customers and compare existing service options before investing.",
    "products_services": ["Core product", "Delivery or support service"],
    "marketing_strategy": "Use local referrals, clear product information, and customer feedback.",
    "operational_plan": "Confirm suppliers, record purchases, and review stock and customer feedback regularly.",
    "risks_and_challenges": ["Demand may vary", "Input prices may change"],
    "mitigation_strategies": ["Start with a small test", "Compare suppliers and keep records"],
    "funding_requirements": "Discuss suitable term credit or working capital with a participating lender.",
    "implementation_roadmap": ["Validate local demand", "Confirm costs and registrations", "Start and review operations"],
    "assumptions": ["The entrepreneur will validate local demand before committing funds."],
}


@pytest.fixture
def seeded_part4(db_session_factory):
    with db_session_factory() as db:
        seed_business_catalog(db)
        seed_government_schemes(db)
        return db.scalar(select(BusinessIdea).where(BusinessIdea.slug == "dairy-farming")).id


@pytest.fixture
def ai_override():
    prior = app.dependency_overrides.get(get_ai_provider)

    def install(provider):
        app.dependency_overrides[get_ai_provider] = lambda: provider

    yield install
    if prior is None:
        app.dependency_overrides.pop(get_ai_provider, None)
    else:
        app.dependency_overrides[get_ai_provider] = prior


def register_and_login(client, email="part4@example.in", language="en", phone="+91 98765 43210"):
    registration = client.post("/api/v1/auth/register", json={
        "full_name": "Part Four User", "email": email, "phone_number": phone,
        "password": PASSWORD, "preferred_language": language,
    })
    assert registration.status_code == 201
    login = client.post("/api/v1/auth/login", data={"username": email, "password": PASSWORD})
    assert login.status_code == 200
    return UUID(registration.json()["data"]["id"]), {"Authorization": f"Bearer {login.json()['access_token']}"}


def valid_plan_content(business_id=None):
    return BusinessPlanContent(
        business_name="Village Dairy", business_category="Dairy",
        business_overview="A local dairy business serving nearby households.",
        target_customers="Nearby households and small shops.",
        market_opportunity="Validate demand and current suppliers in the local area.",
        products_services=["Milk"],
        required_investment={"amount": 100000, "source": "user_provided", "basis": "Entered by the user."},
        equipment_requirements=["Cooling equipment"],
        estimated_monthly_expenses={"amount": 40000, "source": "user_provided", "basis": "Entered by the user."},
        estimated_monthly_revenue={"amount": 60000, "source": "user_provided", "basis": "Entered by the user."},
        estimated_monthly_profit={"amount": 20000, "source": "calculator", "basis": "Existing profit calculator."},
        marketing_strategy="Use local referrals and collect customer feedback.",
        operational_plan="Arrange supply, hygiene, cooling, and delivery routines.",
        risks_and_challenges=["Demand variation"], mitigation_strategies=["Start with local demand checks"],
        funding_requirements="Discuss lending options with a participating institution.",
        potential_relevant_schemes=[], implementation_roadmap=["Validate", "Prepare", "Launch"],
        assumptions=["Figures are estimates."],
    )


def test_scheme_catalog_details_recommendation_and_unverified_status(client, seeded_part4, db_session_factory):
    listing = client.get("/api/v1/schemes")
    assert listing.status_code == 200
    assert listing.json()["data"]["total"] == 5
    assert len(listing.json()["data"]["items"]) == 5
    pmegp = next(item for item in listing.json()["data"]["items"] if item["slug"] == "pmegp")
    assert pmegp["verification_status"] == "requires_verification"
    assert pmegp["official_source_url"].startswith("https://")
    assert "verification_warning" in pmegp
    standup = client.get("/api/v1/schemes/stand-up-india")
    assert standup.status_code == 200
    assert standup.json()["data"]["verification_status"] == "verified"
    assert client.get("/api/v1/schemes/missing-scheme").status_code == 404

    recommendation = client.post("/api/v1/schemes/recommend", json={
        "business_category": "food_processing", "environment": "rural",
        "beneficiary_profile": ["self_help_group"], "project_cost": 500000,
    })
    assert recommendation.status_code == 200
    items = recommendation.json()["data"]["items"]
    assert items
    assert all(item["eligibility_confirmed"] is False for item in items)
    assert all(item["checks_to_confirm"] for item in items)
    assert all(item["eligibility_status"] == "UNKNOWN" for item in items)
    assert "pmfme" in {item["scheme"]["slug"] for item in items}
    assert client.post("/api/v1/schemes/recommend", json={}).status_code == 422
    assert client.post("/api/v1/schemes/recommend", json={
        "business_idea_id": "00000000-0000-0000-0000-000000000001"
    }).status_code == 404
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(GovernmentScheme)) == 5
        pmegp = db.scalar(select(GovernmentScheme).where(GovernmentScheme.slug == "pmegp"))
        pmegp.verification_status = "verified"
        pmegp.status_note = "Test-only reviewer state"
        db.commit()
        assert seed_government_schemes(db) == 5
        assert db.scalar(select(func.count()).select_from(GovernmentScheme)) == 5
        db.refresh(pmegp)
        assert pmegp.verification_status == "verified"
        assert pmegp.status_note == "Test-only reviewer state"


def test_stand_up_india_source_backed_eligibility_remains_advisory(client, seeded_part4):
    matching = client.post("/api/v1/schemes/recommend", json={
        "business_category": "services", "beneficiary_profile": ["woman"],
        "business_sector": "services", "is_greenfield": True, "loan_amount": 2000000,
    })
    assert matching.status_code == 200
    item = next(value for value in matching.json()["data"]["items"] if value["scheme"]["slug"] == "stand-up-india")
    assert item["eligibility_confirmed"] is False
    assert item["eligibility_status"] == "UNKNOWN"
    assert any(check["field"] == "beneficiary_profile" and check["status"] == "PASS" for check in item["eligibility_checks"])
    assert any(check["field"] == "rules_completeness" and check["status"] == "UNKNOWN" for check in item["eligibility_checks"])

    conflict = client.post("/api/v1/schemes/recommend", json={
        "business_category": "services", "beneficiary_profile": ["woman"],
        "business_sector": "services", "is_greenfield": False, "loan_amount": 2000000,
    })
    rejected = next(value for value in conflict.json()["data"]["items"] if value["scheme"]["slug"] == "stand-up-india")
    assert rejected["eligibility_status"] == "FAIL"
    assert any(check["field"] == "is_greenfield" and check["status"] == "FAIL" for check in rejected["eligibility_checks"])


def test_stand_up_india_loan_is_limited_to_85_percent_of_project_cost(client, seeded_part4):
    base = {
        "business_category": "services", "beneficiary_profile": ["woman"],
        "business_sector": "services", "is_greenfield": True,
    }
    within_limit = client.post("/api/v1/schemes/recommend", json={
        **base, "project_cost": 2500000, "loan_amount": 2000000,
    })
    standup = next(
        value for value in within_limit.json()["data"]["items"]
        if value["scheme"]["slug"] == "stand-up-india"
    )
    ratio_check = next(check for check in standup["eligibility_checks"] if check["field"] == "loan_amount")
    assert ratio_check["status"] == "PASS"
    assert standup["eligibility_status"] == "UNKNOWN"

    above_limit = client.post("/api/v1/schemes/recommend", json={
        **base, "project_cost": 2500000, "loan_amount": 2200000,
    })
    standup = next(
        value for value in above_limit.json()["data"]["items"]
        if value["scheme"]["slug"] == "stand-up-india"
    )
    ratio_check = next(check for check in standup["eligibility_checks"] if check["field"] == "loan_amount" and "85%" in check["explanation"])
    assert ratio_check["status"] == "FAIL"

    missing_project_cost = client.post("/api/v1/schemes/recommend", json={
        **base, "loan_amount": 2000000,
    })
    standup = next(
        value for value in missing_project_cost.json()["data"]["items"]
        if value["scheme"]["slug"] == "stand-up-india"
    )
    assert any(check["field"] == "loan_amount" and check["status"] == "UNKNOWN" and "project cost" in check["explanation"] for check in standup["eligibility_checks"])


def test_market_evidence_endpoint_reports_missing_data_without_fabrication(client):
    response = client.get("/api/v1/market-evidence", params={"state": "Test State", "district": "Test District", "village": "Test Village"})
    assert response.status_code == 200
    assert response.json()["data"] == {
        "status": "unavailable", "records": [],
        "message": "No local market evidence has been collected for the requested coverage. No estimate or synthetic result was substituted.",
    }


def test_market_evidence_endpoint_returns_coverage_source_and_date(client, db_session_factory):
    with db_session_factory() as db:
        db.add(MarketEvidence(
            geography_level="district", geography_name="Example District", state="Example State",
            district="Example District", category_slug="dairy", evidence_type="competitor_count",
            value=7, unit="businesses", source_name="Test registry snapshot", source_url="https://example.test/source",
            source_reference_date=date(2026, 1, 15), verification_status="unverified",
            methodology="Temporary isolated test fixture; aggregate record count only.",
        ))
        db.commit()
    response = client.get("/api/v1/market-evidence", params={"state": "Example State", "district": "Example District", "category": "dairy"})
    assert response.status_code == 200
    result = response.json()["data"]
    assert result["status"] == "available"
    assert len(result["records"]) == 1
    assert result["records"][0]["source_name"] == "Test registry snapshot"
    assert result["records"][0]["source_reference_date"] == "2026-01-15"
    assert result["records"][0]["verification_status"] == "unverified"


def test_old_scheme_verification_shows_internal_review_warning():
    scheme = GovernmentSchemeRead(
        id="00000000-0000-0000-0000-000000000001", slug="sample", name="Sample",
        description="Description", target_beneficiaries="Applicants", eligibility_summary="Summary",
        financial_assistance="Not provided", benefits=[], required_documents=[],
        document_checklist_status="Unverified", application_process="Check official source",
        official_source_url="https://example.gov", verification_status="verified", status_note="Reviewed",
        last_verified_at=date(2025, 1, 1),
    )
    assert scheme.verification_status == "verified"
    assert "Internal review is overdue" in scheme.verification_warning
def test_assistant_requires_auth_and_reports_missing_key_without_provider_call(client, ai_override):
    ai_override(None)
    assert client.post("/api/v1/assistant/chat", json={"message": "How do I plan?"}).status_code == 401
    _, headers = register_and_login(client)
    unavailable = client.post("/api/v1/assistant/chat", json={"message": "How do I plan?"}, headers=headers)
    assert unavailable.status_code == 503
    assert unavailable.json()["error"]["message"] == "AI assistant is not configured"


def test_assistant_uses_language_override_and_existing_calculator(client, seeded_part4, ai_override):
    provider = FakeProvider("धन्यवाद, पहले स्थानीय मांग और लागतों की पुष्टि करें।")
    ai_override(provider)
    _, headers = register_and_login(client, language="hi")
    response = client.post("/api/v1/assistant/chat", headers=headers, json={
        "message": "किराना दुकान की योजना कैसे बनाऊँ?",
        "language": "mr",
        "calculation_type": "investment",
        "calculation_inputs": {"equipment_cost": 10000, "working_capital": 5000},
    })
    assert response.status_code == 200
    assert response.json()["data"]["language"] == "mr"
    assert response.json()["data"]["calculation"]["result"]["total_estimated_investment"] == 15000
    assert "Marathi" in provider.calls[0]["user_prompt"]
    assert "Existing Part 3 deterministic calculator" in provider.calls[0]["user_prompt"]


@pytest.mark.parametrize(
    ("provider_error", "expected_status"),
    [
        (AIProviderTimeout("timeout"), 504),
        (AIProviderConfigurationError("secret-like-provider-message"), 503),
        (AIProviderRateLimited("provider-throttle-message"), 429),
        (AIProviderModelNotFound("missing-model-detail"), 503),
        (AIProviderNetworkError("network-address-detail"), 503),
        (AIProviderUnavailable("network failure detail"), 503),
        (AIProviderInvalidResponse("raw response detail"), 502),
    ],
)
def test_assistant_maps_provider_timeouts_to_sanitized_errors(client, ai_override, provider_error, expected_status):
    ai_override(FakeProvider(error=provider_error))
    _, headers = register_and_login(client)
    response = client.post("/api/v1/assistant/chat", headers=headers, json={"message": "How can I find customers?"})
    assert response.status_code == expected_status
    assert str(provider_error) not in response.text
    assert "secret" not in response.text.lower()


@pytest.mark.parametrize(
    ("language", "language_name"),
    [("en", "English"), ("hi", "Hindi"), ("ur", "Urdu"), ("mr", "Marathi")],
)
def test_assistant_passes_each_supported_language_to_provider(client, ai_override, language, language_name):
    provider = FakeProvider("A practical next step is to validate local demand.")
    ai_override(provider)
    _, headers = register_and_login(client, email=f"language-{language}@example.in")
    response = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "How should I find my first customers?", "language": language},
    )
    assert response.status_code == 200
    assert response.json()["data"]["language"] == language
    assert language_name in provider.calls[0]["user_prompt"]


def test_business_plan_generation_finance_provenance_and_owner_crud(
    client, seeded_part4, db_session_factory, ai_override
):
    provider = FakeProvider(json.dumps(NARRATIVE, ensure_ascii=False))
    ai_override(provider)
    owner_id, owner_headers = register_and_login(client)
    _, other_headers = register_and_login(
        client, email="another-part4@example.in", phone="+91 98765 43211"
    )
    payload = {
        "business_idea_id": str(seeded_part4),
        "target_customers": "Nearby dairy households",
        "language": "hi",
    }
    assert client.post("/api/v1/business-plans/generate", json=payload).status_code == 401
    generated = client.post("/api/v1/business-plans/generate", json=payload, headers=owner_headers)
    assert generated.status_code == 201
    generated_data = generated.json()["data"]
    plan_id = generated_data["id"]
    content = generated_data["plan_data"]
    assert generated_data["language"] == "hi"
    assert content["target_customers"] == "Nearby dairy households"
    assert content["required_investment"]["source"] == "catalog_estimate"
    assert content["estimated_monthly_revenue"]["source"] == "catalog_estimate"
    assert content["estimated_monthly_profit"]["source"] == "calculator"
    assert all(item["official_source_url"].startswith("https://") for item in content["potential_relevant_schemes"])
    assert provider.calls[0]["json_response"] is True

    listing = client.get("/api/v1/business-plans", headers=owner_headers)
    assert listing.status_code == 200
    assert listing.json()["data"]["total"] == 1
    assert client.get(f"/api/v1/business-plans/{plan_id}", headers=owner_headers).status_code == 200
    assert client.get(f"/api/v1/business-plans/{plan_id}", headers=other_headers).status_code == 404
    assert client.put(f"/api/v1/business-plans/{plan_id}", headers=other_headers,
                      json={"title": "Stolen"}).status_code == 404
    updated = client.put(f"/api/v1/business-plans/{plan_id}", headers=owner_headers,
                         json={"title": "Dairy plan update"})
    assert updated.status_code == 200
    assert updated.json()["data"]["title"] == "Dairy plan update"
    assert client.delete(f"/api/v1/business-plans/{plan_id}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/v1/business-plans/{plan_id}", headers=owner_headers).status_code == 200
    assert client.get("/api/v1/business-plans", headers=owner_headers).json()["data"]["total"] == 0
    with db_session_factory() as db:
        assert db.get(BusinessPlan, UUID(plan_id)) is None


def test_manual_plan_create_validation_and_cross_user_ownership(client, db_session_factory):
    _, owner_headers = register_and_login(client, email="manual-plan@example.in")
    _, other_headers = register_and_login(client, email="read-other@example.in", phone="+91 98765 43211")
    assert client.get("/api/v1/business-plans").status_code == 401
    content = valid_plan_content()
    created = client.post("/api/v1/business-plans", headers=owner_headers, json={
        "title": "My manually prepared plan", "language": "en", "plan_data": content.model_dump(mode="json")
    })
    assert created.status_code == 201
    plan_id = created.json()["data"]["id"]
    assert client.get(f"/api/v1/business-plans/{plan_id}", headers=other_headers).status_code == 404
    assert client.post("/api/v1/business-plans", headers=owner_headers, json={"title": "bad"}).status_code == 422
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(BusinessPlan)) == 1


def test_plan_generation_rejects_missing_provider_and_invalid_provider_json(client, seeded_part4, ai_override):
    _, headers = register_and_login(client)
    payload = {"business_idea_id": str(seeded_part4)}
    ai_override(None)
    assert client.post("/api/v1/business-plans/generate", headers=headers, json=payload).status_code == 503
    ai_override(FakeProvider("not json"))
    invalid = client.post("/api/v1/business-plans/generate", headers=headers, json=payload)
    assert invalid.status_code == 502
    assert "not json" not in invalid.text


@pytest.mark.parametrize(
    ("provider_error", "expected_status"),
    [
        (AIProviderConfigurationError("credential detail"), 503),
        (AIProviderRateLimited("upstream quota detail"), 503),
        (AIProviderUnavailable("network detail"), 503),
        (AIProviderTimeout("timeout detail"), 504),
        (AIProviderInvalidResponse("malformed provider body"), 502),
    ],
)
def test_plan_generation_maps_provider_errors_without_leaking_details(
    client, seeded_part4, ai_override, provider_error, expected_status
):
    ai_override(FakeProvider(error=provider_error))
    _, headers = register_and_login(client)
    response = client.post(
        "/api/v1/business-plans/generate",
        headers=headers,
        json={"business_idea_id": str(seeded_part4)},
    )
    assert response.status_code == expected_status
    assert str(provider_error) not in response.text
