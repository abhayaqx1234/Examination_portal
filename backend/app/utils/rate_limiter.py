import time
from collections import defaultdict
from threading import Lock
from fastapi import HTTPException, status, Request


class InMemoryRateLimiter:
    """
    Thread-safe sliding-window rate limiter for sensitive endpoints like /auth/login.
    Tracks requests per key (e.g. client IP + endpoint).
    """

    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._history = defaultdict(list)
        self._lock = Lock()

    def check_rate_limit(self, key: str):
        now = time.time()
        with self._lock:
            # Purge expired entries
            cutoff = now - self.window_seconds
            self._history[key] = [t for t in self._history[key] if t > cutoff]

            if len(self._history[key]) >= self.max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Maximum {self.max_requests} attempts per {self.window_seconds} seconds. Please wait before retrying."
                )

            self._history[key].append(now)


# Global instances for reuse
login_rate_limiter = InMemoryRateLimiter(max_requests=10, window_seconds=60)
