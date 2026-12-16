from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError

from app.core.config import Settings, get_settings
from app.main import app
from app.models.support import SupportTicket, SupportTicketActivity
from app.services.support import _pending_reference

PASSWORD = "RuralSupport9!"


def create_support_user(client, email):
    response = client.post("/api/v1/auth/register", json={
        "full_name": "Support Test User", "email": email,
        "phone_number": "+91 98765 43210", "password": PASSWORD, "preferred_language": "en",
    })
    assert response.status_code == 201
    login = client.post("/api/v1/auth/login", data={"username": email, "password": PASSWORD})
    assert login.status_code == 200
    return {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }


def valid_ticket(**updates):
    return {
        "subject": "Cannot update my profile",
        "category": "account_login",
        "description": "The profile page reports an error when I save a supported field.",
        "priority": "medium",
        **updates,
    }


def test_pending_reference_fits_database_column_and_is_unique():
    references = {_pending_reference() for _ in range(100)}
    assert len(references) == 100
    assert all(1 <= len(reference) <= 32 for reference in references)


def test_support_submission_reference_listing_search_and_details_are_persistent(client, db_session_factory):
    owner = create_support_user(client, "support-owner@example.in")
    other = create_support_user(client, "support-other@example.in")

    first = client.post("/api/v1/support/tickets", json=valid_ticket(), headers=owner)
    second = client.post("/api/v1/support/tickets", json=valid_ticket(subject="Business suggestions"), headers=owner)
    assert first.status_code == 201
    assert second.status_code == 201
    first_record = first.json()["data"]
    second_record = second.json()["data"]
    assert first_record["reference_number"].startswith("UDY-")
    assert first_record["reference_number"] != second_record["reference_number"]
    assert first_record["status"] == "open"
    assert first_record["activities"][0]["event_type"] == "created"

    history = client.get("/api/v1/support/tickets", headers=owner)
    assert history.status_code == 200
    assert history.json()["data"]["total"] == 2
    search = client.get(f"/api/v1/support/tickets?reference={first_record['reference_number']}", headers=owner)
    assert search.status_code == 200
    assert search.json()["data"]["total"] == 1
    assert search.json()["data"]["items"][0]["reference_number"] == first_record["reference_number"]

    detail = client.get(f"/api/v1/support/tickets/{first_record['reference_number']}", headers=owner)
    assert detail.status_code == 200
    assert detail.json()["data"]["description"] == valid_ticket()["description"]
    assert client.get(f"/api/v1/support/tickets/{first_record['reference_number']}", headers=other).status_code == 404
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(SupportTicket)) == 2
        assert db.scalar(select(func.count()).select_from(SupportTicketActivity)) == 2


def test_support_input_validation_and_authentication(client):
    owner = create_support_user(client, "support-validation@example.in")
    assert client.post("/api/v1/support/tickets", json=valid_ticket()).status_code == 401
    assert client.post("/api/v1/support/tickets", json=valid_ticket(subject="   "), headers=owner).status_code == 422
    assert client.post("/api/v1/support/tickets", json=valid_ticket(description="   "), headers=owner).status_code == 422
    assert client.post("/api/v1/support/tickets", json=valid_ticket(category="unsupported"), headers=owner).status_code == 422
    assert client.post("/api/v1/support/tickets", json=valid_ticket(user_id="spoofed"), headers=owner).status_code == 422
    assert client.patch("/api/v1/support/admin/tickets/UDY-2026-00001", json={"status": "closed"}, headers=owner).status_code == 403
    assert client.get("/api/v1/support/tickets").status_code == 401


def test_only_allowlisted_admin_can_list_update_and_respond(client, monkeypatch):
    user_headers = create_support_user(client, "support-admin@example.in")
    ticket_response = client.post("/api/v1/support/tickets", json=valid_ticket(), headers=user_headers)
    ticket = ticket_response.json()["data"]
    assert client.get("/api/v1/support/admin/tickets", headers=user_headers).status_code == 403

    monkeypatch.setitem(app.dependency_overrides, get_settings, lambda: Settings(
        support_admin_emails=["support-admin@example.in"]
    ))
    admin_list = client.get("/api/v1/support/admin/tickets?status=open&priority=medium", headers=user_headers)
    assert admin_list.status_code == 200
    assert admin_list.json()["data"]["total"] == 1

    update = client.patch(
        f"/api/v1/support/admin/tickets/{ticket['reference_number']}",
        json={"status": "in_progress", "priority": "high", "response": "We are reviewing this issue."},
        headers=user_headers,
    )
    assert update.status_code == 200
    data = update.json()["data"]
    assert data["status"] == "in_progress"
    assert data["priority"] == "high"
    assert any(item["event_type"] == "status_changed" for item in data["activities"])
    assert any(item["event_type"] == "priority_changed" for item in data["activities"])
    assert any(item["event_type"] == "response" and item["message"] == "We are reviewing this issue." for item in data["activities"])


def test_database_failures_return_sanitized_support_errors(client, monkeypatch):
    headers = create_support_user(client, "support-db-error@example.in")

    def fail(*args, **kwargs):
        raise RuntimeError("secret database connection details")

    monkeypatch.setattr("app.routes.support.create_ticket", fail)
    response = client.post("/api/v1/support/tickets", json=valid_ticket(), headers=headers)
    assert response.status_code == 503
    assert "secret database connection details" not in response.text


def test_sqlalchemy_failure_logs_only_safe_category(client, monkeypatch, caplog):
    headers = create_support_user(client, "support-sql-error@example.in")

    def fail(*args, **kwargs):
        raise OperationalError(
            "INSERT INTO support_tickets (description) VALUES (?)",
            {"description": "private ticket content"},
            RuntimeError("database password must not be logged"),
        )

    monkeypatch.setattr("app.routes.support.create_ticket", fail)
    response = client.post("/api/v1/support/tickets", json=valid_ticket(), headers=headers)
    assert response.status_code == 503
    assert "OperationalError" in caplog.text
    assert "private ticket content" not in caplog.text
    assert "database password must not be logged" not in caplog.text

