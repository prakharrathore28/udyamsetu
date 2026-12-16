"""Make one explicitly requested, real Gemini connectivity check."""

import argparse
from dataclasses import replace
import sys
from time import perf_counter

from app.core.config import get_settings
from app.dependencies.ai import get_ai_provider
from app.services.ai.provider import (
    AIProviderConfigurationError,
    AIProviderInvalidResponse,
    AIProviderModelNotFound,
    AIProviderNetworkError,
    AIProviderRateLimited,
    AIProviderTimeout,
    AIProviderUnavailable,
)
from app.services.ai.gemini import GeminiProvider


def _report_failure(model: str, category: str, started: float, status_code: int | None = None) -> int:
    status = f" http_status={status_code}" if status_code is not None else ""
    latency_ms = round((perf_counter() - started) * 1000)
    print(f"model={model} category={category}{status} latency_ms={latency_ms}")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Send one short request to the configured Gemini model.")
    parser.add_argument(
        "--language",
        choices=("en", "hi", "ur", "mr"),
        default="hi",
        help="Response language (defaults to Hindi to verify a non-English response).",
    )
    language = parser.parse_args().language
    settings = get_settings()
    provider = get_ai_provider()
    if provider is None:
        print("Gemini API key is not configured. Set GEMINI_API_KEY in the backend .env and retry.")
        return 2
    if isinstance(provider, GeminiProvider):
        # This command is an explicit one-request smoke test. Do not replay a
        # generation, including after a rate-limit response.
        provider = replace(provider, retry_rate_limit_once=False)

    language_names = {"en": "English", "hi": "Hindi", "ur": "Urdu", "mr": "Marathi"}
    started = perf_counter()
    try:
        response = provider.generate(
            system_instruction=(
                "You are verifying a business guidance assistant. Reply in the requested language, "
                "in one short sentence, with a practical way to identify first customers."
            ),
            user_prompt=f"Respond in {language_names[language]} with one practical first-customer tip.",
        )
    except AIProviderTimeout as exc:
        return _report_failure(settings.gemini_model, "timeout", started, exc.status_code)
    except AIProviderConfigurationError as exc:
        return _report_failure(settings.gemini_model, "authentication_error", started, exc.status_code)
    except AIProviderModelNotFound as exc:
        return _report_failure(settings.gemini_model, "model_not_found", started, exc.status_code)
    except AIProviderRateLimited as exc:
        return _report_failure(settings.gemini_model, "quota_or_rate_limit", started, exc.status_code)
    except AIProviderInvalidResponse as exc:
        return _report_failure(settings.gemini_model, "invalid_response", started, exc.status_code)
    except AIProviderNetworkError:
        return _report_failure(settings.gemini_model, "network_error", started)
    except AIProviderUnavailable as exc:
        return _report_failure(settings.gemini_model, "server_error", started, exc.status_code)

    latency_ms = round((perf_counter() - started) * 1000)
    if not response.strip():
        return _report_failure(settings.gemini_model, "empty_response", started)
    print(f"model={settings.gemini_model}")
    print(f"language={language} non_empty_response=True latency_ms={latency_ms}")
    print(f"response={response.replace(chr(10), ' ').strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
