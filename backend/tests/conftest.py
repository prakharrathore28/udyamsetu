from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.connection import get_db
from app.main import app
from app.services.assistant_rate_limit import auth_login_limiter
from app.models.user import User  # noqa: F401
from app.models.auth_session import AuthSession  # noqa: F401
from app.utils import tokens

TEST_SIGNING_SECRET = "test-only-signing-secret-with-enough-entropy-12345"


@pytest.fixture
def test_engine() -> Generator[Engine, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def db_session_factory(test_engine: Engine):
    return sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, db_session_factory) -> Generator[TestClient, None, None]:
    monkeypatch.setattr(tokens, "signing_secret", lambda: TEST_SIGNING_SECRET)
    auth_login_limiter().reset()

    def override_get_db():
        with db_session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    original_origins = app.state.settings.cors_origins
    app.state.settings.cors_origins = ["https://testserver"]
    try:
        with TestClient(app, base_url="https://testserver") as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.state.settings.cors_origins = original_origins
