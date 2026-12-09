"""Unit tests for Token-Bucket Rate Limiter (TASK-015, TC-031)."""

from app.core.rate_limit import (
    TOKEN_BUCKET_LUA,
    InMemoryTokenBucketBackend,
    RateLimiter,
    RateLimitRule,
)


def test_token_bucket_allows_burst_then_blocks_with_retry_after() -> None:
    """Verify TC-031: burst up to capacity succeeds, next request returns Retry-After."""
    limiter = RateLimiter(backend=InMemoryTokenBucketBackend())
    rule = RateLimitRule(name="report_submit", capacity=3, refill_per_second=0.1)

    for i in range(3):
        decision = limiter.check("ip:1.2.3.4", rule, now=1000.0 + i)
        assert decision.allowed is True
        assert decision.retry_after_seconds == 0

    blocked = limiter.check("ip:1.2.3.4", rule, now=1002.0)
    assert blocked.allowed is False
    assert blocked.retry_after_seconds >= 1

    # Different IP has its own independent bucket
    other_ip = limiter.check("ip:5.6.7.8", rule, now=1002.0)
    assert other_ip.allowed is True

    # After 10 seconds at 0.1 tokens/sec, 1 token refills
    refilled = limiter.check("ip:1.2.3.4", rule, now=1012.5)
    assert refilled.allowed is True


def test_redis_lua_script_contains_atomic_hmget_and_expire() -> None:
    """Verify Redis Lua script uses atomic HMGET/HMSET and EXPIRE."""
    assert "HMGET" in TOKEN_BUCKET_LUA
    assert "HMSET" in TOKEN_BUCKET_LUA
    assert "EXPIRE" in TOKEN_BUCKET_LUA
