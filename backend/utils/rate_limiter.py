"""Lightweight, dependency-free sliding-window rate limiter middleware for FastAPI/Starlette."""
import threading
import time
from collections import deque
from typing import Deque, Dict, List, Tuple

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding-window rate limiter with bounded bucket cleanup."""

    def __init__(self, max_buckets: int = 10000):
        self._lock = threading.Lock()
        self._hits: Dict[str, Deque[float]] = {}
        self._max_buckets = max_buckets

    def allow(self, key: str, limit: int, window_seconds: int) -> Tuple[bool, int]:
        """Return (allowed, retry_after_seconds)."""
        now = time.monotonic()
        cutoff = now - window_seconds

        with self._lock:
            # Simple eviction if unique client keys exceed cap
            if len(self._hits) > self._max_buckets:
                stale_keys = [
                    k for k, dq in self._hits.items()
                    if not dq or dq[-1] < cutoff
                ]
                for k in stale_keys:
                    self._hits.pop(k, None)

            dq = self._hits.setdefault(key, deque())
            while dq and dq[0] <= cutoff:
                dq.popleft()

            if len(dq) >= limit:
                retry_after = max(1, int(window_seconds - (now - dq[0])))
                return False, retry_after

            dq.append(now)
            return True, 0


# Route-prefix rules: (prefix, max_requests, window_seconds)
DEFAULT_RATE_LIMITS: List[Tuple[str, int, int]] = [
    ("/auth/login", 15, 60),
    ("/auth/register", 10, 60),
    ("/auth/", 30, 60),
    ("/chat/", 30, 60),
    ("/api/web-scraping/", 20, 60),
    ("/api/document-analysis/", 10, 60),
]


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Applies per-client-IP sliding-window rate limits on sensitive route prefixes."""

    def __init__(self, app, rules: List[Tuple[str, int, int]] = None):
        super().__init__(app)
        self.rules = rules or DEFAULT_RATE_LIMITS
        self.limiter = SlidingWindowRateLimiter()

    async def dispatch(self, request: Request, call_next):
        if request.method in ("OPTIONS", "HEAD"):
            return await call_next(request)

        path = request.url.path
        for prefix, limit, window_s in self.rules:
            if path.startswith(prefix):
                forwarded = request.headers.get("x-forwarded-for")
                client_ip = (
                    forwarded.split(",")[0].strip()
                    if forwarded
                    else (request.client.host if request.client else "unknown")
                )
                key = f"{client_ip}:{prefix}"
                allowed, retry_after = self.limiter.allow(key, limit, window_s)
                if not allowed:
                    return JSONResponse(
                        status_code=429,
                        content={"detail": "Too many requests. Please slow down and try again."},
                        headers={"Retry-After": str(retry_after)},
                    )
                break

        return await call_next(request)
