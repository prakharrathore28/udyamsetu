import json
import logging
import re
from datetime import UTC, datetime


def redact_log_message(message: str) -> str:
    # Defense in depth for common credential formats. Avoid logging request bodies.
    message = re.sub(r"(?i)(postgres(?:ql)?(?:\+\w+)?://)[^\s/@]+@", r"\1[redacted]@", message)
    message = re.sub(r"(?i)\bBearer\s+[^\s,;]+", "Bearer [redacted]", message)
    message = re.sub(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", "[redacted]", message)
    message = re.sub(r"\bAIza[A-Za-z0-9_-]{30,}\b", "[redacted]", message)
    return re.sub(
        r"(?i)(\b(?:password|secret_key|api_key|refresh_token|access_token)\s*[=:]\s*)[^\s,;&]+",
        r"\1[redacted]", message,
    )


class JsonLogFormatter(logging.Formatter):
    """Emit bounded structured logs without exception messages or tracebacks."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_log_message(record.getMessage()),
        }
        if record.exc_info:
            payload["exception_type"] = record.exc_info[0].__name__
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonLogFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    # Route server errors through the same formatter, which omits tracebacks.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        server_logger = logging.getLogger(name)
        server_logger.handlers.clear()
        server_logger.propagate = True
