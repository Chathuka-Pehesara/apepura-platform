"""Token-Bucket Rate Limiter with Redis Lua script & In-Memory backend (TASK-015, SEC-007)."""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Coroutine
from dataclasses import dataclass, field
from typing import Any, Protocol

from fastapi import HTTPException, Request

# Atomic Redis Lua script for distributed token-bucket rate limiting
TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local refill_rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local data = redis.call("HMGET", key, "tokens", "last_refill")
local tokens = tonumber(data[1])
local last_refill = tonumber(data[2])

if tokens == nil then
    tokens = capacity
    last_refill = now
else
    local elapsed = math.max(0, now - last_refill)
    tokens = math.min(capacity, tokens + (elapsed * refill_rate))
    last_refill = now
end

if tokens >= 1 then
    tokens = tokens - 1
    redis.call("HMSET", key, "tokens", tokens, "last_refill", last_refill)
    redis.call("EXPIRE", key, math.ceil(capacity / refill_rate) + 60)
    return {1, 0}
else
    local wait_sec = math.ceil((1 - tokens) / refill_rate)
    redis.call("HMSET", key, "tokens", tokens, "last_refill", last_refill)
    redis.call("EXPIRE", key, math.ceil(capacity / refill_rate) + 60)
    return {0, wait_sec}
end
""".strip()


@dataclass(frozen=True)
class RateLimitRule:
    """Token-bucket configuration for an endpoint group."""

    name: str
    capacity: int
    refill_per_second: float


@dataclass(frozen=True)
class RateLimitDecision:
    """Result of a rate-limit check."""

    allowed: bool
    retry_after_seconds: int = 0


class RateLimiterBackend(Protocol):
    """Backend interface for token-bucket state."""

    def consume(self, key: str, rule: RateLimitRule, now: float | None = None) -> RateLimitDecision:
        """Attempt to consume 1 token from key's bucket."""
        ...


@dataclass
class _BucketState:
    tokens: float
    last_refill: float


@dataclass
class InMemoryTokenBucketBackend:
    """In-memory token-bucket backend mirroring TOKEN_BUCKET_LUA for tests."""

    _buckets: dict[str, _BucketState] = field(default_factory=dict)

    def consume(self, key: str, rule: RateLimitRule, now: float | None = None) -> RateLimitDecision:
        ts = now if now is not None else time.time()
        bucket = self._buckets.get(key)
        if bucket is None:
            tokens = float(rule.capacity)
        else:
            elapsed = max(0.0, ts - bucket.last_refill)
            tokens = min(float(rule.capacity), bucket.tokens + elapsed * rule.refill_per_second)

        if tokens >= 1.0:
            self._buckets[key] = _BucketState(tokens=tokens - 1.0, last_refill=ts)
            return RateLimitDecision(allowed=True, retry_after_seconds=0)

        self._buckets[key] = _BucketState(tokens=tokens, last_refill=ts)
        wait_sec = max(1, math.ceil((1.0 - tokens) / rule.refill_per_second))
        return RateLimitDecision(allowed=False, retry_after_seconds=wait_sec)


class RateLimiter:
    """Enforces per-IP and per-user rate limits."""

    def __init__(self, backend: RateLimiterBackend) -> None:
        self._backend = backend

    def check(
        self, subject: str, rule: RateLimitRule, now: float | None = None
    ) -> RateLimitDecision:
        """Check and consume 1 token for subject under rule."""
        key = f"rl:{rule.name}:{subject}"
        return self._backend.consume(key, rule, now=now)


_default_limiter = RateLimiter(backend=InMemoryTokenBucketBackend())


def extract_client_ip(request: Request) -> str:
    """Extract client IP from X-Forwarded-For or socket peer."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limit_dependency(
    rule: RateLimitRule,
    limiter: RateLimiter | None = None,
) -> Callable[[Request], Coroutine[Any, Any, None]]:
    """FastAPI dependency returning 429 + Retry-After when token bucket is exhausted."""
    active_limiter = limiter or _default_limiter

    async def _dependency(request: Request) -> None:
        subject = extract_client_ip(request)
        decision = active_limiter.check(subject, rule)
        if not decision.allowed:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please slow down.",
                headers={"Retry-After": str(decision.retry_after_seconds)},
            )

    return _dependency
