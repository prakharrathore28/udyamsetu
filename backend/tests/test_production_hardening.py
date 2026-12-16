import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def production_settings(**overrides):
    values = {
        "_env_file": None,
        "environment": "production",
        "database_url": "postgresql+psycopg://user:password@db.example.test/udyam?sslmode=verify-full",
        "secret_key": "a-test-only-production-secret-with-more-than-32-bytes",
        "cors_origins": ["https://app.example.test"],
        "allowed_hosts": ["app.example.test"],
    }
    values.update(overrides)
    return Settings(**values)


@pytest.mark.parametrize("overrides", [
    {"secret_key": "replace-with-secret"},
    {"database_url": "sqlite:///production.db"},
    {"cors_origins": ["*"]},
    {"cors_origins": ["http://app.example.test"]},
    {"allowed_hosts": ["*"]},
    {"cors_origins": ["https://other.example.test"]},
])
def test_production_settings_reject_unsafe_configuration(overrides):
    with pytest.raises(ValueError):
        production_settings(**overrides)


def test_production_settings_can_load_a_separate_environment_file(tmp_path):
    env_file = tmp_path / "production.env"
    env_file.write_text(
        "ENVIRONMENT=production\n"
        "DATABASE_URL=postgresql+psycopg://runtime:placeholder@db.example.test/udyam?sslmode=verify-full\n"
        "SECRET_KEY=test-only-production-key-with-more-than-32-bytes\n"
        "CORS_ORIGINS=https://app.example.test\n"
        "ALLOWED_HOSTS=app.example.test\n",
        encoding="utf-8",
    )
    configured = Settings(_env_file=env_file)
    assert configured.environment == "production"
    assert configured.allowed_hosts == ["app.example.test"]


def test_production_docs_disabled_and_security_headers_set():
    app = create_app(production_settings())
    with TestClient(app, base_url="https://app.example.test") as client:
        assert client.get("/docs").status_code == 404
        assert client.get("/redoc").status_code == 404
        assert client.get("/openapi.json").status_code == 404
        response = client.get("/")
        assert response.status_code == 200
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["x-frame-options"] == "DENY"
        assert response.headers["strict-transport-security"].startswith("max-age=")


def test_production_cors_allows_only_configured_origin():
    app = create_app(production_settings())
    with TestClient(app) as client:
        good = client.options(
            "/api/v1/health",
            headers={"Origin": "https://app.example.test", "Access-Control-Request-Method": "GET"},
        )
        bad = client.options(
            "/api/v1/health",
            headers={"Origin": "https://attacker.example.test", "Access-Control-Request-Method": "GET"},
        )
        assert good.headers.get("access-control-allow-origin") == "https://app.example.test"
        assert good.headers.get("access-control-allow-credentials") == "true"
        assert "access-control-allow-origin" not in bad.headers

