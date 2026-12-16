from functools import lru_cache
from pathlib import Path
from typing import Annotated

import re
import os
from urllib.parse import parse_qs, urlsplit

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

DEFAULT_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
CONFIGURED_ENV_FILE = Path(os.environ.get("UDYAM_ENV_FILE", str(DEFAULT_ENV_FILE))).expanduser()


class Settings(BaseSettings):
    """Application settings loaded from environment variables or a local .env file."""

    app_name: str = "Udyam Setu Backend"
    app_version: str = "0.1.0"
    environment: str = "development"
    database_url: str = Field(default="postgresql+psycopg://localhost/udyam_setu", repr=False)
    secret_key: str = Field(default="", repr=False)
    access_token_expire_minutes: int = Field(default=10, ge=10, le=10)
    cors_origins: Annotated[list[str], NoDecode] = Field(default_factory=list)
    allowed_hosts: Annotated[list[str], NoDecode] = Field(default_factory=list)
    support_admin_emails: Annotated[list[str], NoDecode] = Field(default_factory=list)
    logging_level: str = "INFO"
    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_timeout_seconds: float = Field(default=60.0, gt=0, le=120)
    gemini_thinking_level: str = "low"
    auth_login_requests_per_minute: int = Field(default=10, ge=1, le=120)
    assistant_requests_per_minute: int = Field(default=10, ge=1, le=120)
    assistant_max_output_tokens: int = Field(default=2048, ge=64, le=8192)

    model_config = SettingsConfigDict(
        env_file=CONFIGURED_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("allowed_hosts", mode="before")
    @classmethod
    def parse_allowed_hosts(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [host.strip().lower() for host in value.split(",") if host.strip()]
        return [host.strip().lower() for host in value]

    @field_validator("support_admin_emails", mode="before")
    @classmethod
    def parse_support_admin_emails(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [email.strip().lower() for email in value.split(",") if email.strip()]
        return [email.strip().lower() for email in value]

    @field_validator("logging_level")
    @classmethod
    def normalize_logging_level(cls, value: str) -> str:
        return value.upper()

    @field_validator("gemini_model")
    @classmethod
    def validate_gemini_model(cls, value: str) -> str:
        model = value.strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,100}", model):
            raise ValueError("GEMINI_MODEL must be a model identifier")
        return model

    @field_validator("gemini_thinking_level")
    @classmethod
    def validate_gemini_thinking_level(cls, value: str) -> str:
        level = value.strip().lower()
        if level not in {"low", "medium", "high"}:
            raise ValueError("GEMINI_THINKING_LEVEL must be low, medium, or high")
        return level

    @field_validator("environment")
    @classmethod
    def normalize_environment(cls, value: str) -> str:
        return value.strip().lower()

    @model_validator(mode="after")
    def validate_production_configuration(self) -> "Settings":
        if self.environment != "production":
            return self

        if len(self.secret_key.encode("utf-8")) < 32 or self.secret_key.lower().startswith("replace-with-"):
            raise ValueError("Production requires a non-placeholder SECRET_KEY of at least 32 bytes")
        if not self.database_url.lower().startswith("postgresql+psycopg://"):
            raise ValueError("Production requires a PostgreSQL psycopg DATABASE_URL")
        database = urlsplit(self.database_url)
        if (not database.hostname or database.hostname.lower() in {"localhost", "127.0.0.1", "::1"}
                or not database.username or not database.password or not database.path.strip("/")
                or parse_qs(database.query).get("sslmode") != ["verify-full"]):
            raise ValueError("Production requires a remote PostgreSQL URL with credentials and sslmode=verify-full")
        if not self.cors_origins:
            raise ValueError("Production requires at least one exact HTTPS CORS_ORIGINS value")
        if not self.allowed_hosts:
            raise ValueError("Production requires explicit ALLOWED_HOSTS values")
        if any(host == "*" or "/" in host or ":" in host for host in self.allowed_hosts):
            raise ValueError("ALLOWED_HOSTS must contain exact hostnames without ports or wildcards")

        allowed_hosts = set(self.allowed_hosts)
        for origin in self.cors_origins:
            parsed = urlsplit(origin)
            exact_origin = f"{parsed.scheme}://{parsed.netloc}"
            if (
                origin == "*"
                or parsed.scheme != "https"
                or not parsed.hostname
                or parsed.username is not None
                or parsed.password is not None
                or parsed.path
                or parsed.query
                or parsed.fragment
                or origin != exact_origin
            ):
                raise ValueError("Production CORS_ORIGINS must be exact HTTPS origins without paths or wildcards")
            if parsed.hostname.lower() not in allowed_hosts:
                raise ValueError("Every production CORS origin hostname must appear in ALLOWED_HOSTS")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()



