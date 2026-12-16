"""Process-local aggregate counters for sanitized Gemini request telemetry.

These counters contain only outcome categories and timing totals. They are not
exposed in an HTTP response and are intended for diagnostics/tests alongside
the structured per-request log event.
"""

from collections import Counter
from threading import Lock
from typing import Any

_lock = Lock()
_requests: Counter[tuple[str, str]] = Counter()
_duration_ms: Counter[tuple[str, str]] = Counter()


def record_gemini_request(*, outcome: str, category: str, duration_ms: int) -> None:
    key = (outcome, category)
    with _lock:
        _requests[key] += 1
        _duration_ms[key] += max(0, duration_ms)


def gemini_metrics_snapshot() -> dict[str, Any]:
    with _lock:
        return {
            "requests": {f"{outcome}:{category}": count for (outcome, category), count in _requests.items()},
            "duration_ms_total": {f"{outcome}:{category}": total for (outcome, category), total in _duration_ms.items()},
        }
