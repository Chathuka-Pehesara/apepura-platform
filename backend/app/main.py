"""FastAPI Modular Monolith entrypoint."""

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.core.telemetry import CorrelationIdMiddleware
from app.modules.admin.agents import router as agent_ops_router
from app.modules.admin.categories import router as categories_router
from app.modules.auth.pdpa import router as pdpa_router
from app.modules.auth.profile import router as profile_router
from app.modules.auth.router import router as auth_router
from app.modules.authorities.dashboard import router as authority_dashboard_router
from app.modules.authorities.hitl import router as hitl_router
from app.modules.community.router import router as community_router
from app.modules.incidents.router import router as incidents_router
from app.modules.notifications.router import router as notifications_router
from app.modules.reports.media import router as media_router
from app.modules.reports.router import router as reports_router


class HealthResponse(BaseModel):
    """Response schema for API-042 health check."""

    status: str
    platform_name: str
    environment: str
    country_code: str
    ai_enabled: bool


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    cfg = settings or get_settings()
    configure_logging("DEBUG" if cfg.environment == "development" else "INFO")

    app = FastAPI(
        title=cfg.platform_name,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    origins = [o.strip() for o in cfg.cors_allowed_origins.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    app.add_middleware(CorrelationIdMiddleware)

    @app.middleware("http")
    async def add_security_headers(request: object, call_next: object) -> Response:
        """Attach baseline security headers per SEC-009."""
        response: Response = await call_next(request)  # type: ignore[operator]
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @app.get(
        f"{cfg.api_v1_prefix}/health",
        response_model=HealthResponse,
        tags=["Ops"],
        summary="Platform Health Check (API-042)",
    )
    async def health_check() -> HealthResponse:
        """Return service liveness and mode flags (BR-007 AI-optional aware)."""
        return HealthResponse(
            status="ok",
            platform_name=cfg.platform_name,
            environment=cfg.environment,
            country_code=cfg.country_code,
            ai_enabled=cfg.ai_enabled,
        )

    app.include_router(auth_router, prefix=cfg.api_v1_prefix)
    app.include_router(profile_router, prefix=cfg.api_v1_prefix)
    app.include_router(pdpa_router, prefix=cfg.api_v1_prefix)
    app.include_router(reports_router, prefix=cfg.api_v1_prefix)
    app.include_router(media_router, prefix=cfg.api_v1_prefix)
    app.include_router(incidents_router, prefix=cfg.api_v1_prefix)
    app.include_router(community_router, prefix=cfg.api_v1_prefix)
    app.include_router(notifications_router, prefix=cfg.api_v1_prefix)
    app.include_router(agent_ops_router, prefix=cfg.api_v1_prefix)
    app.include_router(categories_router, prefix=cfg.api_v1_prefix)
    app.include_router(hitl_router, prefix=cfg.api_v1_prefix)
    app.include_router(authority_dashboard_router, prefix=cfg.api_v1_prefix)

    return app


app = create_app()
