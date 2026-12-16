from dataclasses import dataclass, field
import json
import logging
import time
from typing import ClassVar

import httpx

from app.services.ai.metrics import record_gemini_request

from app.services.ai.provider import (
    AIProviderConfigurationError,
    AIProviderInvalidResponse,
    AIProviderModelNotFound,
    AIProviderNetworkError,
    AIProviderRateLimited,
    AIProviderTimeout,
    AIProviderUnavailable,
)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
MAX_TRANSIENT_RETRIES = 1
MAX_RETRY_AFTER_SECONDS = 2.0
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GeminiProvider:
    api_key: str = field(repr=False)
    model: str
    timeout_seconds: float = 60.0
    max_output_tokens: int = 2048
    thinking_level: str = "low"
    retry_rate_limit_once: bool = True
    transport: httpx.BaseTransport | None = field(default=None, repr=False, compare=False)

    _INVALID_FINISH_REASONS: ClassVar[frozenset[str]] = frozenset(
        {"SAFETY", "RECITATION", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII"}
    )

    def generate(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        json_response: bool = False,
    ) -> str:
        started_at = time.perf_counter()
        if not self.api_key.strip():
            self._log_failure("not_configured", None, started_at)
            raise AIProviderUnavailable("AI provider is not configured")
        generation_config: dict[str, object] = {"maxOutputTokens": self.max_output_tokens}
        generation_config["thinkingConfig"] = {"thinkingLevel": self.thinking_level.upper()}
        if json_response:
            generation_config["responseMimeType"] = "application/json"
        payload = {
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": generation_config,
        }
        url = f"{GEMINI_API_BASE}/{self.model}:generateContent"
        headers = {"x-goog-api-key": self.api_key, "Content-Type": "application/json"}
        try:
            response = self._post_with_transient_retry(url, headers, payload)
        except httpx.TimeoutException:
            self._log_failure("timeout", None, started_at)
            raise AIProviderTimeout("AI provider request timed out") from None
        except httpx.RequestError:
            self._log_failure("network_error", None, started_at)
            raise AIProviderNetworkError("Gemini network connection failed") from None

        if response.is_error:
            error_status = ""
            error_details = ""
            try:
                body = response.json()
                error = body.get("error", {}) if isinstance(body, dict) else {}
                if isinstance(error, dict):
                    error_status = str(error.get("status", "")).upper()
                    error_details = json.dumps(error, ensure_ascii=True).lower()
            except (ValueError, TypeError, AttributeError):
                pass
            quota_markers = ("resource_exhausted", "rate_limit", "quota_exceeded", "quota exceeded")
            if response.status_code == 429 or any(marker in error_details for marker in quota_markers):
                self._log_failure("quota_or_rate_limit", response.status_code, started_at)
                raise AIProviderRateLimited("AI provider rate limit reached", status_code=response.status_code)
            if response.status_code == 408 or error_status == "DEADLINE_EXCEEDED":
                self._log_failure("timeout", response.status_code, started_at)
                raise AIProviderTimeout("AI provider request timed out", status_code=response.status_code)
            if response.status_code == 404 or error_status == "NOT_FOUND":
                self._log_failure("model_not_found", response.status_code, started_at)
                raise AIProviderModelNotFound("Configured Gemini model was not found", status_code=response.status_code)
            if response.status_code in (401, 403) or error_status in {"UNAUTHENTICATED", "PERMISSION_DENIED"} or any(
                marker in error_details for marker in ("api key not valid", "api key invalid", "invalid api key")
            ):
                self._log_failure("authentication_or_permission", response.status_code, started_at)
                raise AIProviderConfigurationError("AI provider credentials were rejected", status_code=response.status_code)
            if response.status_code >= 500:
                self._log_failure("provider_server_error", response.status_code, started_at)
                raise AIProviderUnavailable(
                    "AI provider is temporarily unavailable", status_code=response.status_code
                )
            self._log_failure("request_rejected", response.status_code, started_at)
            raise AIProviderInvalidResponse("AI provider rejected the request", status_code=response.status_code)
        try:
            body = response.json()
            candidates = body.get("candidates")
            candidate = candidates[0] if isinstance(candidates, list) and candidates else None
            if not isinstance(candidate, dict) or candidate.get("finishReason") in self._INVALID_FINISH_REASONS:
                raise AIProviderInvalidResponse("AI provider returned no usable response")
            parts = candidate.get("content", {}).get("parts", [])
            text_parts = [part["text"] for part in parts if isinstance(part, dict) and isinstance(part.get("text"), str)]
            generated_text = "".join(text_parts).strip()
            if not generated_text:
                raise AIProviderInvalidResponse("AI provider returned no text")
        except AIProviderInvalidResponse:
            self._log_failure("invalid_response", response.status_code, started_at)
            raise
        except (ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
            self._log_failure("invalid_response", response.status_code, started_at)
            raise AIProviderInvalidResponse("AI provider returned an invalid response") from exc
        self._log_success(response.status_code, started_at)
        return generated_text

    def _log_failure(self, category: str, status_code: int | None, started_at: float) -> None:
        # Never log the API key, request headers, provider body, or URL.
        duration_ms = round((time.perf_counter() - started_at) * 1000)
        record_gemini_request(outcome="failure", category=category, duration_ms=duration_ms)
        logger.warning(
            "Gemini request metric outcome=failure category=%s http_status=%s model=%s duration_ms=%s",
            category,
            status_code if status_code is not None else "none",
            self.model,
            duration_ms,
        )

    def _log_success(self, status_code: int, started_at: float) -> None:
        duration_ms = round((time.perf_counter() - started_at) * 1000)
        record_gemini_request(outcome="success", category="generated", duration_ms=duration_ms)
        logger.info(
            "Gemini request metric outcome=success category=generated http_status=%s model=%s duration_ms=%s",
            status_code,
            self.model,
            duration_ms,
        )

    def _post_with_transient_retry(
        self, url: str, headers: dict[str, str], payload: dict[str, object]
    ) -> httpx.Response:
        with httpx.Client(timeout=self.timeout_seconds, transport=self.transport) as client:
            for attempt in range(MAX_TRANSIENT_RETRIES + 1):
                response = client.post(url, headers=headers, json=payload)
                retry_delay: float | None = None
                # Do not replay a generation after a 5xx: the provider may have
                # completed it before returning an ambiguous server error.
                if (
                    self.retry_rate_limit_once
                    and response.status_code == 429
                    and attempt < MAX_TRANSIENT_RETRIES
                ):
                    retry_after = response.headers.get("Retry-After", "")
                    try:
                        requested_delay = float(retry_after)
                    except ValueError:
                        requested_delay = MAX_RETRY_AFTER_SECONDS + 1
                    if 0 <= requested_delay <= MAX_RETRY_AFTER_SECONDS:
                        retry_delay = requested_delay
                if retry_delay is None:
                    return response
                time.sleep(retry_delay)
        return response
