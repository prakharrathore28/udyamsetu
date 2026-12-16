from datetime import datetime
from uuid import UUID

import phonenumbers
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


SUPPORTED_LANGUAGES = {"en", "hi", "ur", "mr"}


def normalize_phone_number(value: str) -> str:
    try:
        parsed = phonenumbers.parse(value.strip(), "IN")
    except phonenumbers.NumberParseException as exc:
        raise ValueError("A valid Indian phone number is required") from exc
    if parsed.country_code != 91 or not phonenumbers.is_valid_number(parsed):
        raise ValueError("A valid Indian phone number is required")
    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)


def validate_password_strength(value: str) -> None:
    if len(value) < 8 or len(value) > 128:
        raise ValueError("Password must be between 8 and 128 characters")
    checks = (
        any(character.islower() for character in value),
        any(character.isupper() for character in value),
        any(character.isdigit() for character in value),
        any(not character.isalnum() for character in value),
    )
    if sum(checks) < 3:
        raise ValueError("Password must use at least three character types")


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: str
    phone_number: str
    preferred_language: str
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone_number: str | None = Field(default=None, min_length=7, max_length=20)
    preferred_language: str | None = None

    @model_validator(mode="after")
    def require_permitted_fields(self) -> "UserUpdateRequest":
        if not self.model_fields_set:
            raise ValueError("At least one profile field must be provided")
        if any(getattr(self, name) is None for name in self.model_fields_set):
            raise ValueError("Profile fields cannot be null")
        return self

    @field_validator("full_name")
    @classmethod
    def clean_full_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned = " ".join(value.split())
        if len(cleaned) < 2:
            raise ValueError("Full name must contain at least two characters")
        return cleaned

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, value: str | None) -> str | None:
        return normalize_phone_number(value) if value is not None else None

    @field_validator("preferred_language")
    @classmethod
    def validate_language(cls, value: str | None) -> str | None:
        if value is not None and value not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported language")
        return value


class LanguagePreferenceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    preferred_language: str

    @field_validator("preferred_language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        if value not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported language")
        return value


class MessageResponse(BaseModel):
    message: str
