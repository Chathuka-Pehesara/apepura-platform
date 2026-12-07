"""Tests for API-042 health endpoint and baseline security headers."""

import httpx
import pytest

from app.core.config import Settings
from app.main import create_app


@pytest.mark.asyncio
async def test_health_endpoint_returns_ok_and_security_headers() -> None:
    """Verify API-042 returns 200 OK with AI-optional default and SEC-009 headers."""
    settings = Settings(
        platform_name="Reality to Resolution",
        environment="test",
        country_code="LK",
        ai_enabled=False,
    )
    app = create_app(settings=settings)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["platform_name"] == "Reality to Resolution"
    assert body["environment"] == "test"
    assert body["country_code"] == "LK"
    assert body["ai_enabled"] is False
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
