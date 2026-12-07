"""Unit tests for OpenTelemetry and Correlation ID propagation (TASK-004)."""

import json
import logging
import uuid

import httpx
import pytest

from app.core.config import Settings
from app.core.logging import JsonFormatter
from app.core.telemetry import (
    CORRELATION_ID_HEADER,
    correlation_id_ctx,
    inject_trace_context,
)
from app.main import create_app


def test_json_formatter_includes_context_correlation_id() -> None:
    """Verify JsonFormatter reads correlation_id from contextvars."""
    token = correlation_id_ctx.set("cid-test-123")
    try:
        formatter = JsonFormatter()
        record = logging.LogRecord(
            name="apepura.test",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="hello",
            args=(),
            exc_info=None,
        )
        parsed = json.loads(formatter.format(record))
        assert parsed["correlation_id"] == "cid-test-123"
        assert parsed["message"] == "hello"
    finally:
        correlation_id_ctx.reset(token)


def test_inject_trace_context_propagates_correlation_id() -> None:
    """Verify worker job payloads inherit the active correlation_id."""
    token = correlation_id_ctx.set("cid-worker-456")
    try:
        enriched = inject_trace_context({"report_id": "rep-1"})
        assert enriched["report_id"] == "rep-1"
        assert enriched["correlation_id"] == "cid-worker-456"
    finally:
        correlation_id_ctx.reset(token)


@pytest.mark.asyncio
async def test_correlation_id_middleware_generates_and_preserves_header() -> None:
    """Verify middleware generates UUID when absent and echoes provided header."""
    app = create_app(settings=Settings(environment="test"))
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        res_generated = await client.get("/api/v1/health")
        assert res_generated.status_code == 200
        generated_cid = res_generated.headers[CORRELATION_ID_HEADER]
        uuid.UUID(generated_cid)

        res_echo = await client.get(
            "/api/v1/health",
            headers={CORRELATION_ID_HEADER: "custom-cid-789"},
        )
        assert res_echo.status_code == 200
        assert res_echo.headers[CORRELATION_ID_HEADER] == "custom-cid-789"
