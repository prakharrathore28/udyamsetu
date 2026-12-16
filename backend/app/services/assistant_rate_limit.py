from collections import defaultdict, deque
from threading import Lock
from time import monotonic


class SlidingWindowRateLimiter:
    """Per-process sliding-window limiter with bounded client-key storage."""

    def __init__(self, requests: int, window_seconds: float = 60.0, max_clients: int = 4096) -> None:
        self.requests = requests
        self.window_seconds = window_seconds
        self.max_clients = max_clients
        self._events: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            events = self._events[key]
            while events and events[0] <= cutoff:
                events.popleft()
            if len(events) >= self.requests:
                return False
            events.append(now)
            if len(self._events) > self.max_clients:
                stale = [client for client, times in self._events.items() if not times or times[-1] <= cutoff]
                for client in stale:
                    self._events.pop(client, None)
                while len(self._events) > self.max_clients:
                    oldest = min(self._events, key=lambda client: self._events[client][-1] if self._events[client] else 0)
                    self._events.pop(oldest, None)
            return True

    def reset(self) -> None:
        """Clear counters for isolated tests; do not call from application routes."""
        with self._lock:
            self._events.clear()


def assistant_limiter() -> SlidingWindowRateLimiter:
    from app.core.config import get_settings

    return _global_limiter(get_settings().assistant_requests_per_minute)


def auth_login_limiter() -> SlidingWindowRateLimiter:
    from app.core.config import get_settings

    return _global_limiter(get_settings().auth_login_requests_per_minute)


_LIMITERS: dict[int, SlidingWindowRateLimiter] = {}


def _global_limiter(requests: int) -> SlidingWindowRateLimiter:
    limiter = _LIMITERS.get(requests)
    if limiter is None:
        limiter = SlidingWindowRateLimiter(requests)
        _LIMITERS[requests] = limiter
    return limiter
