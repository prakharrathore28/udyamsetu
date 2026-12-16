import sys
from types import SimpleNamespace

import pytest

from app.scripts import verify_gemini
from app.services.ai.provider import (
    AIProviderConfigurationError,
    AIProviderInvalidResponse,
    AIProviderModelNotFound,
    AIProviderNetworkError,
    AIProviderRateLimited,
    AIProviderTimeout,
    AIProviderUnavailable,
)


class FakeProvider:
    def __init__(self, result="नमस्ते", error=None):
        self.result = result
        self.error = error

    def generate(self, **_kwargs):
        if self.error:
            raise self.error
        return self.result


def setup_smoke(monkeypatch, provider):
    monkeypatch.setattr(verify_gemini, "get_settings", lambda: SimpleNamespace(gemini_model="gemini-test"))
    monkeypatch.setattr(verify_gemini, "get_ai_provider", lambda: provider)
    monkeypatch.setattr(sys, "argv", ["verify_gemini"])


def test_smoke_success_reports_model_language_and_actual_answer(monkeypatch, capsys):
    setup_smoke(monkeypatch, FakeProvider("sensitive sample answer"))

    assert verify_gemini.main() == 0
    output = capsys.readouterr().out
    assert "model=gemini-test" in output
    assert "language=hi non_empty_response=True" in output
    assert "response=sensitive sample answer" in output


@pytest.mark.parametrize(
    ("error", "category"),
    [
        (AIProviderConfigurationError("private credential detail"), "authentication_error"),
        (AIProviderModelNotFound("private model detail"), "model_not_found"),
        (AIProviderRateLimited("private quota detail"), "quota_or_rate_limit"),
        (AIProviderNetworkError("private network detail"), "network_error"),
        (AIProviderTimeout("private timeout detail"), "timeout"),
        (AIProviderUnavailable("private server detail", status_code=503), "server_error http_status=503"),
        (AIProviderInvalidResponse("private response body"), "invalid_response"),
    ],
)
def test_smoke_reports_only_sanitized_failure_category(monkeypatch, capsys, error, category):
    setup_smoke(monkeypatch, FakeProvider(error=error))

    assert verify_gemini.main() == 1
    output = capsys.readouterr().out
    assert category in output
    assert str(error) not in output


def test_smoke_reports_missing_configuration_without_attempting_request(monkeypatch, capsys):
    setup_smoke(monkeypatch, None)

    assert verify_gemini.main() == 2
    assert "not configured" in capsys.readouterr().out
