from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
import pytest
from sqlalchemy import select

from app.models.user import User
from app.utils.passwords import verify_password
from tests.conftest import TEST_SIGNING_SECRET

GOOD_PASSWORD = "StrongPass9!"
REGISTRATION = {
    "full_name": "Ravi Kumar",
    "email": "ravi@example.in",
    "phone_number": "+91 98765 43210",
    "password": GOOD_PASSWORD,
    "preferred_language": "en",
}


def register(client, payload=None):
    return client.post("/api/v1/auth/register", json=payload or REGISTRATION)


def login(client, email="ravi@example.in", password=GOOD_PASSWORD):
    return client.post("/api/v1/auth/login", data={"username": email, "password": password})


def create_account_and_token(client):
    registered = register(client)
    assert registered.status_code == 201
    token_response = login(client)
    assert token_response.status_code == 200
    return registered.json()["data"], token_response.json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def csrf_headers(client):
    return {
        "Origin": "https://testserver",
        "X-CSRF-Token": client.cookies.get("udyam_csrf", ""),
    }


def replace_client_cookie(client, name, value):
    for cookie in client.cookies.jar:
        if cookie.name == name:
            cookie.value = value
            client.cookies.jar.set_cookie(cookie)
            return
    raise AssertionError("Expected test cookie is missing")


def test_registration_stores_argon2_hash_and_returns_safe_user(client, db_session_factory):
    response = register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["success"] is True
    assert body["data"]["email"] == "ravi@example.in"
    assert "hashed_password" not in response.text
    assert "password" not in body["data"]
    with db_session_factory() as db:
        user = db.scalar(select(User).where(User.email == "ravi@example.in"))
        assert user is not None
        assert user.hashed_password != GOOD_PASSWORD
        assert user.hashed_password.startswith("$argon2id$")
        assert verify_password(GOOD_PASSWORD, user.hashed_password)


def test_registration_rejects_duplicate_email_case_insensitively(client):
    assert register(client).status_code == 201
    duplicate = dict(REGISTRATION, email="RAVI@example.in")
    response = register(client, duplicate)
    assert response.status_code == 409
    assert response.json()["error"]["message"] == "An account with this email already exists"


@pytest.mark.parametrize(
    "changes",
    [
        {"email": "not-an-email"},
        {"password": "weak"},
        {"phone_number": "123"},
        {"preferred_language": "ta"},
    ],
)
def test_registration_rejects_invalid_fields(client, changes):
    response = register(client, dict(REGISTRATION, **changes))
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_registration_requires_fields_and_rejects_privileged_fields(client):
    assert client.post("/api/v1/auth/register", json={}).status_code == 422
    response = register(client, dict(REGISTRATION, is_active=False, is_verified=True))
    assert response.status_code == 422


def test_login_returns_oauth2_bearer_token(client):
    register(client)
    response = login(client)
    assert response.status_code == 200
    token_data = response.json()
    assert token_data["token_type"] == "bearer"
    assert token_data["expires_in"] == 600
    assert response.headers["cache-control"] == "no-store"
    assert "udyam_refresh" in response.headers["set-cookie"]
    assert "HttpOnly" in response.headers["set-cookie"]
    assert "Secure" in response.headers["set-cookie"]
    assert "SameSite=lax" in response.headers["set-cookie"]
    claims = jwt.decode(token_data["access_token"], TEST_SIGNING_SECRET, algorithms=["HS256"])
    assert UUID(claims["sub"])
    assert claims["exp"] > claims["iat"]


@pytest.mark.parametrize(
    ("email", "password"),
    [("ravi@example.in", "WrongPass9!"), ("missing@example.in", GOOD_PASSWORD)],
)
def test_login_uses_generic_error_for_invalid_credentials(client, email, password):
    register(client)
    response = login(client, email, password)
    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Email or password is incorrect"
    assert "access_token" not in response.text


def test_login_rate_limit_returns_429_after_configured_attempts(client):
    from app.core.config import get_settings

    for _ in range(get_settings().auth_login_requests_per_minute):
        assert login(client, email="missing@example.in", password="WrongPass9!").status_code == 401
    limited = login(client, email="missing@example.in", password="WrongPass9!")
    assert limited.status_code == 429
    assert limited.json()["error"]["message"] == "Too many sign-in attempts; try again shortly"


def test_profile_requires_token_and_returns_only_public_fields(client):
    assert client.get("/api/v1/users/me").status_code == 401
    user, token = create_account_and_token(client)
    response = client.get("/api/v1/users/me", headers=auth_headers(token))
    assert response.status_code == 200
    assert response.json()["data"]["id"] == user["id"]
    assert response.json()["data"]["preferred_language"] == "en"
    assert "hashed_password" not in response.text


def test_invalid_and_expired_tokens_are_rejected(client):
    assert client.get("/api/v1/users/me", headers=auth_headers("not-a-jwt")).status_code == 401
    now = datetime.now(UTC)
    expired = jwt.encode(
        {
            "sub": "00000000-0000-0000-0000-000000000001",
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
            "type": "access",
        },
        TEST_SIGNING_SECRET,
        algorithm="HS256",
    )
    assert client.get("/api/v1/users/me", headers=auth_headers(expired)).status_code == 401


def test_expired_token_with_a_valid_session_is_rejected(client):
    _, token = create_account_and_token(client)
    claims = jwt.decode(token, TEST_SIGNING_SECRET, algorithms=["HS256"])
    now = datetime.now(UTC)
    expired = jwt.encode(
        {"sub": claims["sub"], "sid": claims["sid"], "iat": now - timedelta(minutes=2),
         "exp": now - timedelta(minutes=1), "type": "access"},
        TEST_SIGNING_SECRET,
        algorithm="HS256",
    )
    assert client.get("/api/v1/users/me", headers=auth_headers(expired)).status_code == 401


def test_inactive_users_cannot_use_protected_routes(client, db_session_factory):
    _, token = create_account_and_token(client)
    with db_session_factory() as db:
        user = db.scalar(select(User).where(User.email == "ravi@example.in"))
        assert user is not None
        user.is_active = False
        db.commit()
    response = client.get("/api/v1/users/me", headers=auth_headers(token))
    assert response.status_code == 403


def test_profile_update_changes_only_permitted_fields(client):
    _, token = create_account_and_token(client)
    response = client.put(
        "/api/v1/users/me",
        json={"full_name": "Ravi Kumar Singh", "phone_number": "9876543211"},
        headers=auth_headers(token),
    )
    assert response.status_code == 200
    assert response.json()["data"]["full_name"] == "Ravi Kumar Singh"
    assert response.json()["data"]["phone_number"] == "+919876543211"
    refreshed = client.get("/api/v1/users/me", headers=auth_headers(token))
    assert refreshed.status_code == 200
    assert refreshed.json()["data"]["full_name"] == "Ravi Kumar Singh"
    assert refreshed.json()["data"]["phone_number"] == "+919876543211"
    assert client.put("/api/v1/users/me", json={"is_active": False}, headers=auth_headers(token)).status_code == 422
    assert client.put("/api/v1/users/me", json={}, headers=auth_headers(token)).status_code == 422


@pytest.mark.parametrize("language", ["en", "hi", "ur", "mr"])
def test_supported_language_preferences_are_saved(client, language):
    _, token = create_account_and_token(client)
    response = client.patch(
        "/api/v1/users/me/language",
        json={"preferred_language": language},
        headers=auth_headers(token),
    )
    assert response.status_code == 200
    assert response.json()["data"]["preferred_language"] == language
    refreshed = client.get("/api/v1/users/me", headers=auth_headers(token))
    assert refreshed.status_code == 200
    assert refreshed.json()["data"]["preferred_language"] == language


def test_unsupported_language_is_rejected(client):
    _, token = create_account_and_token(client)
    response = client.patch(
        "/api/v1/users/me/language",
        json={"preferred_language": "ta"},
        headers=auth_headers(token),
    )
    assert response.status_code == 422


def test_openapi_documents_oauth2_authentication_flow(client):
    spec = client.get("/openapi.json").json()
    login_operation = spec["paths"]["/api/v1/auth/login"]["post"]
    login_schema = login_operation["requestBody"]["content"]
    assert "application/x-www-form-urlencoded" in login_schema
    profile_operation = spec["paths"]["/api/v1/users/me"]["get"]
    security_name = profile_operation["security"][0]
    scheme = spec["components"]["securitySchemes"][next(iter(security_name))]
    assert scheme["type"] == "oauth2"
    assert scheme["flows"]["password"]["tokenUrl"] == "/api/v1/auth/login"


def test_password_change_requires_current_password_and_invalidates_old_password(client):
    _, token = create_account_and_token(client)
    headers = auth_headers(token)
    bad_current = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "Incorrect9!", "new_password": "NewStrong9!"},
        headers=headers,
    )
    assert bad_current.status_code == 400

    changed = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": GOOD_PASSWORD, "new_password": "NewStrong9!"},
        headers=headers,
    )
    assert changed.status_code == 200
    assert "current_password" not in changed.text.lower()
    assert "hashed_password" not in changed.text.lower()
    assert changed.json()["data"]["message"] == "Password updated"
    assert client.get("/api/v1/users/me", headers=headers).status_code == 401
    assert login(client, password=GOOD_PASSWORD).status_code == 401
    assert login(client, password="NewStrong9!").status_code == 200


def test_password_change_rejects_weak_new_password(client):
    _, token = create_account_and_token(client)
    response = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": GOOD_PASSWORD, "new_password": "weak"},
        headers=auth_headers(token),
    )
    assert response.status_code == 422


def test_refresh_rotates_opaque_cookie_and_preserves_session(client, db_session_factory):
    _, access = create_account_and_token(client)
    old_refresh = client.cookies.get("udyam_refresh")
    from hashlib import sha256
    from sqlalchemy import select
    from app.models.auth_session import AuthSession
    with db_session_factory() as db:
        stored = db.scalar(select(AuthSession).where(AuthSession.token_hash == sha256(old_refresh.encode("ascii")).hexdigest()))
        assert stored is not None
        assert stored.token_hash != old_refresh
        assert stored.consumed_at is None
    response = client.post("/api/v1/auth/refresh", headers=csrf_headers(client))
    assert response.status_code == 200
    assert response.json()["expires_in"] == 600
    assert client.cookies.get("udyam_refresh") != old_refresh
    with db_session_factory() as db:
        stored = db.scalar(select(AuthSession).where(AuthSession.token_hash == sha256(old_refresh.encode("ascii")).hexdigest()))
        assert stored is not None and stored.consumed_at is not None and stored.replaced_by_id is not None
    assert client.get("/api/v1/users/me", headers=auth_headers(response.json()["access_token"])).status_code == 200
    assert client.get("/api/v1/users/me", headers=auth_headers(access)).status_code == 200


def test_refresh_requires_exact_origin_and_csrf(client):
    create_account_and_token(client)
    refresh = client.cookies.get("udyam_refresh")
    csrf = client.cookies.get("udyam_csrf")
    missing_csrf = client.post("/api/v1/auth/refresh", headers={"Origin": "https://testserver"})
    assert missing_csrf.status_code == 403
    wrong_origin = client.post(
        "/api/v1/auth/refresh",
        headers={"Origin": "https://attacker.example", "X-CSRF-Token": csrf},
    )
    assert wrong_origin.status_code == 403
    assert client.cookies.get("udyam_refresh") == refresh


def test_refresh_reuse_after_grace_revokes_entire_session(client, monkeypatch):
    from app.routes import auth as auth_routes

    _, access = create_account_and_token(client)
    original_refresh = client.cookies.get("udyam_refresh")
    first = client.post("/api/v1/auth/refresh", headers=csrf_headers(client))
    assert first.status_code == 200
    monkeypatch.setattr(auth_routes, "CONCURRENT_REFRESH_GRACE_SECONDS", 0)
    replace_client_cookie(client, "udyam_refresh", original_refresh)
    reused = client.post("/api/v1/auth/refresh", headers=csrf_headers(client))
    assert reused.status_code == 401
    assert client.get("/api/v1/users/me", headers=auth_headers(access)).status_code == 401


def test_concurrent_refresh_replay_within_grace_does_not_revoke_session(client):
    create_account_and_token(client)
    refresh = client.cookies.get("udyam_refresh")
    first = client.post("/api/v1/auth/refresh", headers=csrf_headers(client))
    assert first.status_code == 200
    rotated_refresh = first.cookies.get("udyam_refresh")
    replace_client_cookie(client, "udyam_refresh", refresh)
    concurrent_replay = client.post("/api/v1/auth/refresh", headers=csrf_headers(client))
    assert concurrent_replay.status_code == 409
    replace_client_cookie(client, "udyam_refresh", rotated_refresh)
    next_rotation = client.post("/api/v1/auth/refresh", headers=csrf_headers(client))
    assert next_rotation.status_code == 200


def test_logout_revokes_access_immediately(client):
    _, access = create_account_and_token(client)
    response = client.post("/api/v1/auth/logout", headers=csrf_headers(client))
    assert response.status_code == 200
    assert client.get("/api/v1/users/me", headers=auth_headers(access)).status_code == 401
    assert client.cookies.get("udyam_refresh") is None


def test_second_session_is_revoked_after_password_change(client):
    _, first_access = create_account_and_token(client)
    second_login = login(client)
    assert second_login.status_code == 200
    second_access = second_login.json()["access_token"]
    changed = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": GOOD_PASSWORD, "new_password": "NewStrong9!"},
        headers=auth_headers(first_access),
    )
    assert changed.status_code == 200
    assert client.get("/api/v1/users/me", headers=auth_headers(first_access)).status_code == 401
    assert client.get("/api/v1/users/me", headers=auth_headers(second_access)).status_code == 401
