"""Async SQLAlchemy repository helpers backed by hosted Supabase PostgreSQL + PostGIS."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from geoalchemy2 import Geometry
from geoalchemy2.elements import WKTElement
from sqlalchemy import cast, func, select

from app.core.database import generate_uuid7, get_session_factory
from app.core.models import User
from app.modules.auth.schemas import AuthUserSummary
from app.modules.incidents.models import CitizenReport, Incident, IncidentCategory
from app.modules.incidents.schemas import PublicIncidentPin
from app.modules.reports.schemas import MyReportSummary, ReportCreatedResponse, ReportCreatePayload


async def upsert_user_with_password(
    *,
    email: str,
    password_hash: str,
    full_name: str | None = None,
    phone: str | None = None,
    lang: str = "en",
) -> AuthUserSummary:
    """Create or update a user row in Supabase with salted scrypt password hash."""
    norm_email = email.strip().lower()
    factory = get_session_factory()
    async with factory() as session:
        result = await session.execute(select(User).where(User.email == norm_email))
        user = result.scalar_one_or_none()
        if user is None:
            user = User(
                id=generate_uuid7(),
                email=norm_email,
                display_name=full_name.strip() if full_name else None,
                phone_e164=phone.strip() if phone else None,
                password_hash=password_hash,
                preferred_lang=lang,
                is_active=True,
                created_at=datetime.now(UTC),
            )
            session.add(user)
        else:
            user.password_hash = password_hash
            if full_name:
                user.display_name = full_name.strip()
            if phone:
                user.phone_e164 = phone.strip()
        await session.commit()
        await session.refresh(user)
        return AuthUserSummary(
            id=user.id,
            preferred_lang=user.preferred_lang,
            roles=["ROLE-02"],
            organization_id=user.organization_id,
            display_name=user.display_name,
        )


async def get_user_credentials(email: str) -> tuple[AuthUserSummary, str | None] | None:
    """Load a user summary and stored password_hash from Supabase by email."""
    norm_email = email.strip().lower()
    factory = get_session_factory()
    async with factory() as session:
        result = await session.execute(select(User).where(User.email == norm_email))
        user = result.scalar_one_or_none()
        if user is None:
            return None
        return (
            AuthUserSummary(
                id=user.id,
                preferred_lang=user.preferred_lang,
                roles=["ROLE-02"],
                organization_id=user.organization_id,
                display_name=user.display_name,
            ),
            user.password_hash,
        )


async def get_or_create_db_user(identifier: str, lang: str = "en") -> AuthUserSummary:
    """Get or create a user row in Supabase for OTP verification."""
    norm = identifier.strip().lower()
    is_email = "@" in norm
    factory = get_session_factory()
    async with factory() as session:
        stmt = select(User).where(User.email == norm if is_email else User.phone_e164 == norm)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        if user is None:
            user = User(
                id=generate_uuid7(),
                email=norm if is_email else None,
                phone_e164=None if is_email else norm,
                preferred_lang=lang,
                is_active=True,
                created_at=datetime.now(UTC),
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)
        return AuthUserSummary(
            id=user.id,
            preferred_lang=user.preferred_lang,
            roles=["ROLE-02"],
            organization_id=user.organization_id,
            display_name=user.display_name,
        )


async def create_report_and_incident_db(
    *,
    reporter_id: uuid.UUID,
    payload: ReportCreatePayload,
    ai_enabled: bool = False,
) -> ReportCreatedResponse:
    """Persist CitizenReport + Incident with PostGIS coordinates atomically in Supabase."""
    now = datetime.now(UTC)
    point = WKTElement(f"POINT({payload.lng} {payload.lat})", srid=4326)
    cat_code = payload.category_code.strip().upper()
    factory = get_session_factory()

    async with factory() as session:
        # Idempotency check
        existing_res = await session.execute(
            select(CitizenReport).where(CitizenReport.idempotency_key == payload.idempotency_key)
        )
        existing = existing_res.scalar_one_or_none()
        if existing is not None and existing.incident_id is not None:
            inc_res = await session.execute(
                select(Incident).where(Incident.id == existing.incident_id)
            )
            inc = inc_res.scalar_one()
            return ReportCreatedResponse(
                report_id=existing.id,
                incident_id=inc.id,
                reference_code=inc.reference_code,
                status=inc.status,
                adm1_pcode=inc.adm1_pcode,
                adm2_pcode=inc.adm2_pcode,
                adm3_pcode=inc.adm3_pcode,
                adm4_pcode=inc.adm4_pcode,
                road_name=f"{payload.lat:.4f}, {payload.lng:.4f}",
                ai_queued=ai_enabled,
                created_at=existing.created_at,
            )

        # Ensure category exists
        cat_res = await session.execute(
            select(IncidentCategory).where(IncidentCategory.code == cat_code)
        )
        category = cat_res.scalar_one_or_none()
        if category is None:
            category = IncidentCategory(
                id=generate_uuid7(),
                code=cat_code,
                name_i18n={"en": cat_code.replace("_", " ").title()},
                attribute_schema={},
                is_active=True,
            )
            session.add(category)
            await session.flush()

        # Ensure user exists (guards against stale JWT issued before DB persistence)
        user_res = await session.execute(select(User).where(User.id == reporter_id))
        if user_res.scalar_one_or_none() is None:
            session.add(
                User(
                    id=reporter_id,
                    preferred_lang=payload.language,
                    is_active=True,
                    created_at=now,
                )
            )
            await session.flush()

        incident_id = generate_uuid7()
        report_id = generate_uuid7()
        ref_code = f"R2R-{incident_id.hex[-7:].upper()}"

        incident = Incident(
            id=incident_id,
            reference_code=ref_code,
            category_id=category.id,
            status="REPORTED",
            severity="MEDIUM",
            severity_score=50,
            reliability_score=50,
            public_geom=point,
            category_attributes=payload.category_attributes,
            is_ai_triaged=False,
            created_at=now,
        )
        session.add(incident)
        await session.flush()

        report = CitizenReport(
            id=report_id,
            idempotency_key=payload.idempotency_key,
            reporter_id=reporter_id,
            incident_id=incident_id,
            category_id=category.id,
            raw_text=payload.raw_text,
            language=payload.language,
            raw_geom=point,
            category_attributes=payload.category_attributes,
            created_at=now,
        )
        session.add(report)
        await session.commit()

        return ReportCreatedResponse(
            report_id=report_id,
            incident_id=incident_id,
            reference_code=ref_code,
            status=incident.status,
            road_name=f"{payload.lat:.4f}, {payload.lng:.4f}",
            ai_queued=ai_enabled,
            created_at=now,
        )


async def list_my_reports_db(reporter_id: uuid.UUID) -> list[MyReportSummary]:
    """Return all reports submitted by the given user from Supabase."""
    factory = get_session_factory()
    async with factory() as session:
        stmt = (
            select(CitizenReport, Incident, IncidentCategory)
            .join(Incident, CitizenReport.incident_id == Incident.id)
            .join(IncidentCategory, CitizenReport.category_id == IncidentCategory.id)
            .where(CitizenReport.reporter_id == reporter_id)
            .order_by(CitizenReport.created_at.desc())
        )
        rows = (await session.execute(stmt)).all()
        return [
            MyReportSummary(
                report_id=report.id,
                incident_id=inc.id,
                reference_code=inc.reference_code,
                category_code=cat.code,
                status=inc.status,
                created_at=report.created_at,
            )
            for report, inc, cat in rows
        ]


async def list_public_incidents_db(limit: int = 50) -> list[PublicIncidentPin]:
    """Return anonymized public incidents with exact lat/lng from Supabase PostGIS."""
    factory = get_session_factory()
    async with factory() as session:
        lat_expr = func.ST_Y(cast(Incident.public_geom, Geometry))
        lng_expr = func.ST_X(cast(Incident.public_geom, Geometry))
        stmt = (
            select(
                Incident.id,
                Incident.reference_code,
                IncidentCategory.code,
                Incident.sub_category_code,
                Incident.status,
                Incident.severity,
                lat_expr.label("lat"),
                lng_expr.label("lng"),
                Incident.adm3_pcode,
                Incident.reliability_score,
                Incident.created_at,
            )
            .join(IncidentCategory, Incident.category_id == IncidentCategory.id)
            .order_by(Incident.created_at.desc())
            .limit(limit)
        )
        rows = (await session.execute(stmt)).all()
        return [
            PublicIncidentPin(
                id=row.id,
                reference_code=row.reference_code,
                category_code=row.code,
                sub_category_code=row.sub_category_code,
                status=row.status,
                severity=row.severity,
                lat=float(row.lat),
                lng=float(row.lng),
                adm3_pcode=row.adm3_pcode,
                road_name=f"{float(row.lat):.4f}, {float(row.lng):.4f}",
                reliability_score=int(row.reliability_score),
                created_at=row.created_at,
            )
            for row in rows
        ]
