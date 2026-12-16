from types import SimpleNamespace

import httpx
import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings
from app.dependencies.ai import get_ai_provider
from app.services.ai.gemini import GeminiProvider
from app.services.ai.metrics import gemini_metrics_snapshot
from app.services.ai.provider import (
    AIProviderConfigurationError,
    AIProviderInvalidResponse,
    AIProviderModelNotFound,
    AIProviderNetworkError,
    AIProviderRateLimited,
    AIProviderTimeout,
    AIProviderUnavailable,
)


def test_provider_posts_to_configured_model_with_key_header_and_parses_response():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["key_header"] = request.headers.get("x-goog-api-key")
        seen["body"] = request.read().decode()
        return httpx.Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": "नमस्ते, पहले स्थानीय मांग जाँचें।"}]}}]},
            request=request,
        )

    provider = GeminiProvider(
        api_key="test-only-key",
        model="gemini-3.8-flash",
        transport=httpx.MockTransport(handler),
    )
    result = provider.generate(
        system_instruction="Respond in Hindi.",
        user_prompt="Give one business planning tip.",
        json_response=True,
    )

    assert result.startswith("नमस्ते")
    assert seen["url"].endswith("/gemini-3.8-flash:generateContent")
    assert seen["key_header"] == "test-only-key"
    assert "test-only-key" not in repr(provider)
    assert '"responseMimeType":"application/json"' in seen["body"]
    assert '"thinkingConfig":{"thinkingLevel":"LOW"}' in seen["body"]
    metrics = gemini_metrics_snapshot()
    assert metrics["requests"].get("success:generated", 0) >= 1
    assert metrics["duration_ms_total"].get("success:generated", -1) >= 0


@pytest.mark.parametrize(
    ("status_code", "expected_error"),
    [
        (401, AIProviderConfigurationError),
        (403, AIProviderConfigurationError),
        (429, AIProviderRateLimited),
        (500, AIProviderUnavailable),
        (404, AIProviderModelNotFound),
        (408, AIProviderTimeout),
        (400, AIProviderInvalidResponse),
    ],
)
def test_provider_maps_upstream_statuses_without_exposing_response_body(status_code, expected_error):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, text="sensitive upstream response body", request=request)

    provider = GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(handler))
    with pytest.raises(expected_error) as caught:
        provider.generate(system_instruction="rules", user_prompt="hello")
    assert "sensitive upstream response body" not in str(caught.value)
    assert "test-key" not in str(caught.value)
    assert caught.value.status_code == status_code


@pytest.mark.parametrize(
    "response_data",
    [
        {},
        {"candidates": []},
        {"candidates": [{"finishReason": "SAFETY", "content": {"parts": []}}]},
        {"candidates": [{"content": {"parts": [{"text": "  "}]}}]},
        {"not_candidates": True},
    ],
)
def test_provider_rejects_empty_safety_blocked_and_malformed_responses(response_data):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=response_data, request=request)

    provider = GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(handler))
    with pytest.raises(AIProviderInvalidResponse):
        provider.generate(system_instruction="rules", user_prompt="hello")


def test_provider_maps_timeouts_and_network_failures():
    def timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("upstream timed out", request=request)

    def network_failure(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection failed", request=request)

    with pytest.raises(AIProviderTimeout):
        GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(timeout)).generate(
            system_instruction="rules", user_prompt="hello"
        )
    with pytest.raises(AIProviderNetworkError):
        GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(network_failure)).generate(
            system_instruction="rules", user_prompt="hello"
        )

    metrics = gemini_metrics_snapshot()
    assert metrics["requests"].get("failure:timeout", 0) >= 1
    assert metrics["requests"].get("failure:network_error", 0) >= 1


def test_provider_does_not_retry_ambiguous_server_errors(monkeypatch, caplog):
    import app.services.ai.gemini as gemini_module

    calls = 0
    sleeps = []

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(503, request=request)

    monkeypatch.setattr(gemini_module.time, "sleep", sleeps.append)
    provider = GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(handler))
    with pytest.raises(AIProviderUnavailable):
        provider.generate(system_instruction="rules", user_prompt="hello")
    assert calls == 1
    assert sleeps == []
    assert "category=provider_server_error http_status=503" in caplog.text
    assert "test-key" not in caplog.text


def test_provider_retries_rate_limit_once_only_with_short_retry_after(monkeypatch):
    import app.services.ai.gemini as gemini_module

    calls = 0
    sleeps = []

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(429, headers={"Retry-After": "0"}, request=request)
        return httpx.Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": "Recovered response"}]}}]},
            request=request,
        )

    monkeypatch.setattr(gemini_module.time, "sleep", sleeps.append)
    provider = GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(handler))
    assert provider.generate(system_instruction="rules", user_prompt="hello") == "Recovered response"
    assert calls == 2
    assert sleeps == [0]


def test_provider_does_not_retry_rate_limit_without_short_retry_after():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(429, request=request)

    provider = GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(handler))
    with pytest.raises(AIProviderRateLimited):
        provider.generate(system_instruction="rules", user_prompt="hello")
    assert calls == 1


@pytest.mark.parametrize(
    "error_message",
    ["API key not valid. Please pass a valid API key.", "Invalid API key"],
)
def test_provider_recognizes_invalid_key_from_sanitized_error_category(error_message):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400,
            json={"error": {"status": "INVALID_ARGUMENT", "message": error_message}},
            request=request,
        )

    provider = GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(handler))
    with pytest.raises(AIProviderConfigurationError) as caught:
        provider.generate(system_instruction="rules", user_prompt="hello")
    assert error_message not in str(caught.value)


def test_provider_recognizes_quota_error_even_when_google_returns_forbidden():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            403,
            json={"error": {"status": "RESOURCE_EXHAUSTED", "message": "Daily quota exceeded"}},
            request=request,
        )

    provider = GeminiProvider("test-key", "gemini-3.8-flash", transport=httpx.MockTransport(handler))
    with pytest.raises(AIProviderRateLimited) as caught:
        provider.generate(system_instruction="rules", user_prompt="hello")
    assert "Daily quota" not in str(caught.value)


def test_provider_configuration_uses_secret_setting_and_model_setting(monkeypatch):
    from app.dependencies import ai

    monkeypatch.setattr(
        ai,
        "get_settings",
        lambda: SimpleNamespace(
            gemini_api_key=SecretStr("  configured-test-key  "),
            gemini_model="gemini-test-model",
            gemini_timeout_seconds=7.0,
            gemini_thinking_level="medium",
            assistant_max_output_tokens=512,
        ),
    )
    provider = get_ai_provider()
    assert isinstance(provider, GeminiProvider)
    assert provider.api_key == "configured-test-key"
    assert provider.model == "gemini-test-model"
    assert provider.timeout_seconds == 7.0
    assert provider.thinking_level == "medium"
    assert provider.max_output_tokens == 512

    monkeypatch.setattr(ai, "get_settings", lambda: SimpleNamespace(gemini_api_key=SecretStr("  ")))
    assert get_ai_provider() is None


@pytest.mark.parametrize("bad_model", ["", "../model", "model:generateContent", "model with spaces"])
def test_configuration_rejects_non_identifier_model_names(bad_model):
    with pytest.raises(ValidationError):
        Settings(gemini_model=bad_model)
