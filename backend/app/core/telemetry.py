"""OpenTelemetry tracing and Correlation ID propagation (NFR-016, SEC-018)."""

import uuid
from contextvars import ContextVar
from typing import Any

from opentelemetry import trace
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

CORRELATION_ID_HEADER = "X-Correlation-ID"

correlation_id_ctx: ContextVar[str | None] = ContextVar("correlation_id", default=None)


def get_correlation_id() -> str | None:
    """Return the current request or worker correlation ID."""
    return correlation_id_ctx.get()


def set_correlation_id(value: str | None) -> None:
    """Set the current correlation ID in contextvars."""
    correlation_id_ctx.set(value)


def inject_trace_context(payload: dict[str, Any]) -> dict[str, Any]:
    """Attach correlation_id and active OTel trace_id to async worker payloads."""
    enriched = dict(payload)
    cid = get_correlation_id() or str(uuid.uuid4())
    enriched["correlation_id"] = cid
    span = trace.get_current_span()
    span_ctx = span.get_span_context()
    if span_ctx and span_ctx.is_valid:
        enriched["trace_id"] = format(span_ctx.trace_id, "032x")
    return enriched


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Ensure every HTTP request has a correlation ID propagated to logs and responses."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        incoming = request.headers.get(CORRELATION_ID_HEADER)
        cid = incoming.strip() if incoming and incoming.strip() else str(uuid.uuid4())
        token = correlation_id_ctx.set(cid)

        span = trace.get_current_span()
        if span.is_recording():
            span.set_attribute("apepura.correlation_id", cid)

        try:
            response = await call_next(request)
        finally:
            correlation_id_ctx.reset(token)

        response.headers[CORRELATION_ID_HEADER] = cid
        return response
