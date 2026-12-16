import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def settings(**overrides):
    values = dict(_env_file=None, environment="production",
                  database_url="postgresql+psycopg://test:placeholder@db.example.test/app?sslmode=verify-full",
                  secret_key="test-only-secret-with-at-least-32-characters",
                  cors_origins=["https://app.example.test"], allowed_hosts=["app.example.test"])
    values.update(overrides)
    return Settings(**values)


def test_production_static_allowlist_and_headers():
    with TestClient(create_app(settings()), base_url="https://app.example.test") as client:
        page = client.get("/")
        assert page.status_code == 200 and "text/html" in page.headers["content-type"]
        assert "script-src 'self'" in page.headers["content-security-policy"]
        assert "strict-transport-security" in page.headers
        assert client.get("/frontend/api-client.js").status_code == 200
        assert client.get("/assets/udyam-times-market.json").status_code == 200
        assert client.get("/frontend/serve_frontend.py").status_code == 404
        assert client.get("/docs").status_code == 404
        assert client.get("/api/v1/users/me").status_code == 401


def test_registration_abuse_limit_does_not_write_data():
    with TestClient(create_app(settings()), base_url="https://app.example.test") as client:
        for _ in range(5):
            assert client.post("/api/v1/auth/register", json={}).status_code == 422
        response = client.post("/api/v1/auth/register", json={})
        assert response.status_code == 429
        assert response.headers["retry-after"] == "60"


@pytest.mark.parametrize("url", [
    "postgresql+psycopg://test:placeholder@localhost/app?sslmode=verify-full",
    "postgresql+psycopg://test:placeholder@db.example.test/app?sslmode=disable",
    "postgresql+psycopg://test:placeholder@db.example.test/app",
])
def test_production_rejects_insecure_database_urls(url):
    with pytest.raises(ValueError):
        settings(database_url=url)
