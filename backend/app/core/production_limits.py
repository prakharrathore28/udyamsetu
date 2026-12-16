"""Single-worker production abuse limits. Shared gateway limits are needed at scale."""
from fastapi import Request

from app.services.assistant_rate_limit import SlidingWindowRateLimiter


class ProductionLimits:
    def __init__(self):
        self.rules = {
            "/api/v1/auth/register": SlidingWindowRateLimiter(5),
            "/api/v1/auth/login": SlidingWindowRateLimiter(10),
            "/api/v1/support/tickets": SlidingWindowRateLimiter(10),
            "/api/v1/assistant/chat": SlidingWindowRateLimiter(20),
        }

    def permits(self, request: Request) -> bool:
        rule = self.rules.get(request.url.path) if request.method == "POST" else None
        if rule is None:
            return True
        # Uvicorn must trust only the actual ingress proxy for forwarded IPs.
        # Without a trusted proxy this is the peer address, potentially shared.
        peer = request.client.host if request.client else "unknown"
        return rule.allow(peer)
