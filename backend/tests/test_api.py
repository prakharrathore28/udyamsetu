from fastapi.testclient import TestClient

from sqlalchemy.engine import make_url
from app.core.config import Settings, get_settings
from app.routes import health as health_routes


def test_root_returns_backend_identity(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["name"] == "Udyam Setu Backend"
    assert body["data"]["version"]


def test_health_returns_version_environment_and_timestamp(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["status"] == "ok"
    assert data["version"]
    assert data["environment"]
    assert data["timestamp"].endswith("+00:00")


def test_database_health_reports_success_when_probe_succeeds(
    client: TestClient, monkeypatch
) -> None:
    monkeypatch.setattr(health_routes, "check_database_connection", lambda: True)
    response = client.get("/api/v1/health/db")
    assert response.status_code == 200
    assert response.json() == {"success": True, "data": {"status": "ok"}}


def test_database_health_reports_unavailable_when_probe_fails(
    client: TestClient, monkeypatch
) -> None:
    monkeypatch.setattr(health_routes, "check_database_connection", lambda: False)
    response = client.get("/api/v1/health/db")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert "database_url" not in response.text.lower()


def test_application_starts_and_settings_parse_environment(monkeypatch) -> None:
    monkeypatch.setenv("APP_NAME", "Udyam test")
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:3000, https://example.test")
    configured = Settings(_env_file=None)
    assert configured.app_name == "Udyam test"
    assert configured.cors_origins == ["http://localhost:3000", "https://example.test"]


def test_database_health_error_does_not_expose_configured_secrets(
    client: TestClient, monkeypatch
) -> None:
    monkeypatch.setattr(health_routes, "check_database_connection", lambda: False)
    response = client.get("/api/v1/health/db")
    settings = get_settings()
    password = make_url(settings.database_url).password

    assert response.status_code == 503
    for secret in (password, settings.secret_key):
        if secret:
            assert secret not in response.text

