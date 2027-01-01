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
from app.modules.geo import models as _geo_models  # noqa: F401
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
        roles = await _fetch_user_roles(session, user.id)
        return AuthUserSummary(
            id=user.id,
            preferred_lang=user.preferred_lang,
            roles=roles,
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
        roles = await _fetch_user_roles(session, user.id)
        return (
            AuthUserSummary(
                id=user.id,
                preferred_lang=user.preferred_lang,
                roles=roles,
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
        roles = await _fetch_user_roles(session, user.id)
        return AuthUserSummary(
            id=user.id,
            preferred_lang=user.preferred_lang,
            roles=roles,
            organization_id=user.organization_id,
            display_name=user.display_name,
        )


async def create_report_and_incident_db(
    *,
    reporter_id: uuid.UUID,
    payload: ReportCreatePayload,
    ai_enabled: bool = False,
    triage_result: dict[str, object] | None = None,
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

        merged_attrs = dict(payload.category_attributes)
        if triage_result:
            merged_attrs["agent_triage"] = triage_result

        sev_raw = triage_result.get("severity") if triage_result else None
        sev_score_raw = triage_result.get("severity_score") if triage_result else None
        rel_score_raw = triage_result.get("reliability_score") if triage_result else None
        sub_cat_raw = triage_result.get("sub_category_code") if triage_result else None

        incident = Incident(
            id=incident_id,
            reference_code=ref_code,
            category_id=category.id,
            sub_category_code=str(sub_cat_raw) if isinstance(sub_cat_raw, str) else None,
            status="REPORTED",
            severity=str(sev_raw) if isinstance(sev_raw, str) else "MEDIUM",
            severity_score=int(sev_score_raw) if isinstance(sev_score_raw, int) else 50,
            reliability_score=int(rel_score_raw) if isinstance(rel_score_raw, int) else 50,
            public_geom=point,
            category_attributes=merged_attrs,
            is_ai_triaged=bool(triage_result.get("is_ai_triaged")) if triage_result else False,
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
                Incident.category_attributes,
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
                road_name=(
                    str((row.category_attributes or {}).get("location_name")).strip()
                    if (row.category_attributes or {}).get("location_name")
                    else f"{float(row.lat):.4f}, {float(row.lng):.4f}"
                ),
                reliability_score=int(row.reliability_score),
                created_at=row.created_at,
            )
            for row in rows
        ]


def build_supabase_public_url(storage_key: str) -> str:
    """Build the public object URL for a Supabase Storage object."""
    from app.core.config import get_settings

    cfg = get_settings()
    base = cfg.supabase_url.rstrip("/")
    bucket = cfg.supabase_storage_bucket
    return f"{base}/storage/v1/object/public/{bucket}/{storage_key}"


async def get_incident_detail_db(incident_id: uuid.UUID) -> object | None:
    """Fetch full incident details, linked report text, and attached photos from Supabase."""
    from app.modules.incidents.models import Evidence
    from app.modules.incidents.schemas import EvidencePhotoItem, IncidentDetailResponse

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
                Incident.is_ai_triaged,
                Incident.category_attributes,
                Incident.created_at,
            )
            .join(IncidentCategory, Incident.category_id == IncidentCategory.id)
            .where(Incident.id == incident_id)
        )
        row = (await session.execute(stmt)).first()
        if row is None:
            return None

        rep_res = await session.execute(
            select(CitizenReport)
            .where(CitizenReport.incident_id == incident_id)
            .order_by(CitizenReport.created_at.asc())
            .limit(1)
        )
        first_report = rep_res.scalar_one_or_none()

        ev_res = await session.execute(
            select(Evidence)
            .where(Evidence.incident_id == incident_id)
            .order_by(Evidence.created_at.desc())
        )
        evidence_rows = ev_res.scalars().all()
        photos = [
            EvidencePhotoItem(
                id=ev.id,
                url=build_supabase_public_url(ev.storage_key),
                media_type=ev.media_type,
                created_at=ev.created_at,
            )
            for ev in evidence_rows
        ]

        return IncidentDetailResponse(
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
            evidence_count=len(photos),
            confirmation_count=0,
            is_ai_triaged=bool(row.is_ai_triaged),
            description=first_report.raw_text if first_report else None,
            report_id=first_report.id if first_report else None,
            evidence=photos,
            agent_triage=(
                row.category_attributes.get("agent_triage")
                if isinstance(row.category_attributes, dict)
                else None
            ),
        )


async def upload_report_photo_db(
    *,
    report_id: uuid.UUID,
    owner_id: uuid.UUID,
    file_bytes: bytes,
    content_type: str,
    filename: str,
) -> dict[str, object]:
    """Upload a photo to Supabase Storage and save an Evidence row linked to the report."""
    import hashlib

    import httpx

    from app.core.config import get_settings
    from app.modules.incidents.models import Evidence

    cfg = get_settings()
    if not cfg.supabase_url or not cfg.supabase_service_role_key:
        raise RuntimeError(
            "Supabase Storage is not configured. "
            "Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env."
        )

    factory = get_session_factory()
    async with factory() as session:
        rep_res = await session.execute(select(CitizenReport).where(CitizenReport.id == report_id))
        report = rep_res.scalar_one_or_none()
        if report is None or report.incident_id is None:
            raise LookupError("Report not found.")
        if report.reporter_id != owner_id:
            raise PermissionError("You can only attach photos to your own reports.")

        ext = "jpg"
        if "png" in content_type:
            ext = "png"
        elif "webp" in content_type:
            ext = "webp"
        elif "." in filename:
            ext = filename.rsplit(".", 1)[-1].lower()[:5]

        evidence_id = generate_uuid7()
        storage_key = f"reports/{report.id}/{evidence_id}.{ext}"
        upload_url = (
            f"{cfg.supabase_url.rstrip('/')}/storage/v1/object/"
            f"{cfg.supabase_storage_bucket}/{storage_key}"
        )

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                upload_url,
                headers={
                    "Authorization": f"Bearer {cfg.supabase_service_role_key}",
                    "apikey": cfg.supabase_service_role_key,
                    "Content-Type": content_type,
                    "x-upsert": "true",
                },
                content=file_bytes,
            )
        if resp.status_code not in {200, 201}:
            raise RuntimeError(
                f"Supabase Storage upload failed ({resp.status_code}): {resp.text[:200]}"
            )

        now = datetime.now(UTC)
        digest = hashlib.sha256(file_bytes).hexdigest()
        ev = Evidence(
            id=evidence_id,
            report_id=report.id,
            incident_id=report.incident_id,
            media_type="IMAGE",
            storage_key=storage_key,
            scan_status="CLEAN",
            sha256_hash=digest,
            created_at=now,
        )
        session.add(ev)
        await session.commit()

        return {
            "id": str(evidence_id),
            "url": build_supabase_public_url(storage_key),
            "media_type": "IMAGE",
            "created_at": now.isoformat(),
        }


_ALLOWED_SEQUENTIAL_TRANSITIONS: dict[str, str] = {
    "REPORTED": "TRIAGED",
    "OPEN": "TRIAGED",
    "TRIAGED": "VERIFIED",
    "VERIFIED": "RESOLVED",
}


async def _fetch_user_roles(session: object, user_id: uuid.UUID) -> list[str]:
    """Return RBAC role codes assigned to user_id in Supabase, defaulting to ROLE-02."""
    from sqlalchemy.ext.asyncio import AsyncSession

    from app.core.models import Role, UserRole

    assert isinstance(session, AsyncSession)
    stmt = (
        select(Role.code)
        .join(UserRole, UserRole.role_id == Role.id)
        .where(UserRole.user_id == user_id)
    )
    codes = list((await session.execute(stmt)).scalars().all())
    return codes if codes else ["ROLE-02"]


async def transition_incident_status_db(
    *,
    incident_id: uuid.UUID,
    target_status: str,
) -> dict[str, object]:
    """Enforce strict sequential transitions and persist status permanently in Supabase."""
    target = target_status.strip().upper()
    factory = get_session_factory()
    async with factory() as session:
        res = await session.execute(select(Incident).where(Incident.id == incident_id))
        inc = res.scalar_one_or_none()
        if inc is None:
            raise LookupError("Incident not found.")

        current = inc.status.upper()
        if current == "RESOLVED":
            raise ValueError("Incident is already RESOLVED and cannot be changed.")

        expected_next = _ALLOWED_SEQUENTIAL_TRANSITIONS.get(current)
        if expected_next != target:
            raise ValueError(
                f"Invalid transition {current} -> {target}. "
                f"Next allowed status is {expected_next or 'NONE'}."
            )

        if target == "RESOLVED":
            attrs = inc.category_attributes or {}
            dossier = attrs.get("dossier_draft")
            if (
                isinstance(dossier, dict)
                and dossier.get("status") == "DRAFT_PENDING_APPROVAL"
            ):
                raise ValueError(
                    "Please approve or reject the outgoing letter draft before resolving."
                )

        inc.status = target
        await session.commit()
        return {
            "incident_id": str(inc.id),
            "previous_status": current,
            "status": target,
        }


async def find_nearby_open_incidents_db(
    *,
    lat: float,
    lng: float,
    radius_m: int = 100,
    limit: int = 10,
) -> list[dict[str, object]]:
    """AG-003: Query open incidents within radius_m using PostGIS ST_DWithin."""
    point = WKTElement(f"POINT({lng} {lat})", srid=4326)
    lat_expr = func.ST_Y(cast(Incident.public_geom, Geometry))
    lng_expr = func.ST_X(cast(Incident.public_geom, Geometry))
    dist_expr = func.ST_Distance(Incident.public_geom, point)
    factory = get_session_factory()
    async with factory() as session:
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
                Incident.category_attributes,
                Incident.created_at,
                dist_expr.label("distance_m"),
            )
            .join(IncidentCategory, Incident.category_id == IncidentCategory.id)
            .where(Incident.status != "RESOLVED")
            .where(func.ST_DWithin(Incident.public_geom, point, radius_m))
            .order_by(dist_expr.asc())
            .limit(limit)
        )
        rows = (await session.execute(stmt)).all()
        return [
            {
                "id": row.id,
                "reference_code": row.reference_code,
                "category_code": row.code,
                "sub_category_code": row.sub_category_code,
                "status": row.status,
                "severity": row.severity,
                "lat": float(row.lat),
                "lng": float(row.lng),
                "adm3_pcode": row.adm3_pcode,
                "road_name": (
                    str((row.category_attributes or {}).get("location_name")).strip()
                    if (row.category_attributes or {}).get("location_name")
                    else f"{float(row.lat):.4f}, {float(row.lng):.4f}"
                ),
                "reliability_score": int(row.reliability_score),
                "created_at": row.created_at,
                "distance_m": round(float(row.distance_m), 1),
            }
            for row in rows
        ]


async def save_dossier_draft_on_incident_db(
    *,
    incident_id: uuid.UUID,
) -> dict[str, object] | None:
    """AG-005: Build & save a DRAFT_PENDING_APPROVAL dossier in Supabase when verified."""
    from agents.nodes.ag005_dossier import generate_dossier_payload

    from app.modules.incidents.models import Evidence

    factory = get_session_factory()
    async with factory() as session:
        lat_expr = func.ST_Y(cast(Incident.public_geom, Geometry))
        lng_expr = func.ST_X(cast(Incident.public_geom, Geometry))
        res = await session.execute(
            select(Incident, lat_expr.label("lat"), lng_expr.label("lng")).where(
                Incident.id == incident_id
            )
        )
        row = res.first()
        if row is None:
            return None
        inc = row[0]
        coords = f"{float(row.lat):.5f}, {float(row.lng):.5f}"

        rep_res = await session.execute(
            select(CitizenReport)
            .where(CitizenReport.incident_id == incident_id)
            .order_by(CitizenReport.created_at.asc())
            .limit(1)
        )
        first_report = rep_res.scalar_one_or_none()
        ev_count = (
            await session.execute(
                select(func.count(Evidence.id)).where(Evidence.incident_id == incident_id)
            )
        ).scalar() or 0

        attrs = dict(inc.category_attributes or {})
        raw_triage = attrs.get("agent_triage")
        triage: dict[str, object] = raw_triage if isinstance(raw_triage, dict) else {}
        raw_proposed = triage.get("proposed_authority")
        proposed: dict[str, object] = (
            raw_proposed
            if isinstance(raw_proposed, dict)
            else {"authority_name": "Pending Authority Assignment", "authority_type": "LOCAL"}
        )

        summary_source = (
            str(triage["ai_summary"])
            if triage.get("ai_summary")
            else (first_report.raw_text if first_report else "Verified road hazard.")
        )

        dossier = generate_dossier_payload(
            incident_id=str(inc.id),
            reference_code=inc.reference_code,
            proposed_authority=proposed,
            summary_text=summary_source,
            severity=inc.severity,
            evidence_count=int(ev_count),
            confirmation_count=0,
        )

        # Upgrade letter content with formal LLM-drafted plain-text letter when AI is enabled
        from agents.llm_client import draft_authority_letter_with_llm, resolve_llm_config

        from app.core.config import get_settings

        llm_cfg = resolve_llm_config(get_settings())
        if llm_cfg is not None:
            letter = draft_authority_letter_with_llm(
                config=llm_cfg,
                reference_code=inc.reference_code,
                recipient_authority=str(
                    proposed.get("authority_name", "Responsible Road Authority")
                ),
                severity=inc.severity,
                issue_summary=summary_source,
                coordinates=coords,
                evidence_count=int(ev_count),
            )
            if letter is not None:
                dossier["subject"] = letter["subject"]
                dossier["body_markdown"] = letter["body"]

        attrs["dossier_draft"] = dossier
        inc.category_attributes = attrs
        await session.commit()
        return dossier


async def list_pending_dossiers_db() -> list[dict[str, object]]:
    """Return all incidents whose dossier_draft status is DRAFT_PENDING_APPROVAL."""
    factory = get_session_factory()
    async with factory() as session:
        rows = (
            (await session.execute(select(Incident).order_by(Incident.created_at.desc())))
            .scalars()
            .all()
        )
        pending: list[dict[str, object]] = []
        for inc in rows:
            attrs = inc.category_attributes or {}
            dossier = attrs.get("dossier_draft")
            if isinstance(dossier, dict) and dossier.get("status") in {
                "DRAFT_PENDING_APPROVAL",
                "REJECTED",
            }:
                pending.append(dossier)
        return pending


async def decide_dossier_db(
    *,
    incident_id: uuid.UUID,
    decision: str,
    actor_id: str,
) -> dict[str, object]:
    """Approve or reject a pending AG-005 dossier draft in Supabase."""
    factory = get_session_factory()
    async with factory() as session:
        res = await session.execute(select(Incident).where(Incident.id == incident_id))
        inc = res.scalar_one_or_none()
        if inc is None:
            raise LookupError("Incident not found.")
        attrs = dict(inc.category_attributes or {})
        dossier = attrs.get("dossier_draft")
        if not isinstance(dossier, dict):
            raise LookupError("No dossier draft found for this incident.")
        dossier = dict(dossier)
        dossier["status"] = decision
        dossier["decided_by"] = actor_id
        dossier["decided_at"] = datetime.now(UTC).isoformat()
        attrs["dossier_draft"] = dossier
        inc.category_attributes = attrs
        await session.commit()
        return dossier


async def check_repair_evidence_db(*, incident_id: uuid.UUID) -> dict[str, object]:
    """AG-006: Evaluate repair evidence readiness from Supabase evidence rows."""
    from agents.nodes.ag006_verify import evaluate_repair_evidence

    from app.modules.incidents.models import Evidence

    factory = get_session_factory()
    async with factory() as session:
        ev_rows = (
            (
                await session.execute(
                    select(Evidence).where(Evidence.incident_id == incident_id)
                )
            )
            .scalars()
            .all()
        )
        has_before = any(not ev.is_post_repair for ev in ev_rows)
        has_after = any(ev.is_post_repair for ev in ev_rows)
        return evaluate_repair_evidence(
            has_before_photo=has_before,
            has_after_photo=has_after,
            visual_repair_score=0.0,
            community_resolved_confirmations=0,
            community_disputed_count=0,
        )


async def load_agent_states_db() -> dict[str, bool]:
    """Load persisted agent kill-switch states from immutable audit_logs (DB-025)."""
    from app.core.models import AuditLog

    defaults: dict[str, bool] = {f"AG-00{i}": True for i in range(1, 8)}
    factory = get_session_factory()
    async with factory() as session:
        rows = (
            (
                await session.execute(
                    select(AuditLog)
                    .where(AuditLog.action == "AGENT_TOGGLED")
                    .order_by(AuditLog.created_at.asc())
                )
            )
            .scalars()
            .all()
        )
        for row in rows:
            diff = row.diff_json or {}
            agent_id = str(diff.get("agent_id", ""))
            if agent_id in defaults and "enabled" in diff:
                defaults[agent_id] = bool(diff["enabled"])
        return defaults


async def save_agent_toggle_db(*, agent_id: str, enabled: bool, actor_id: str) -> None:
    """Persist an agent kill-switch toggle to immutable audit_logs in Supabase."""
    from app.core.models import AuditLog

    factory = get_session_factory()
    async with factory() as session:
        entry = AuditLog(
            id=generate_uuid7(),
            correlation_id=generate_uuid7(),
            actor_id=actor_id,
            actor_type="HUMAN",
            action="AGENT_TOGGLED",
            entity_type="agents",
            entity_id=uuid.uuid5(uuid.NAMESPACE_DNS, agent_id),
            diff_json={"agent_id": agent_id, "enabled": enabled},
            created_at=datetime.now(UTC),
        )
        session.add(entry)
        await session.commit()


async def delete_my_resolved_report_db(*, report_id: uuid.UUID, owner_id: uuid.UUID) -> None:
    """Permanently delete a user's own report only if its incident status is RESOLVED."""
    from sqlalchemy import delete as sa_delete

    from app.modules.incidents.models import Evidence

    factory = get_session_factory()
    async with factory() as session:
        rep_res = await session.execute(select(CitizenReport).where(CitizenReport.id == report_id))
        report = rep_res.scalar_one_or_none()
        if report is None:
            raise LookupError("Report not found.")
        if report.reporter_id != owner_id:
            raise PermissionError("You can only delete your own reports.")

        incident_id = report.incident_id
        inc = None
        if incident_id is not None:
            inc_res = await session.execute(select(Incident).where(Incident.id == incident_id))
            inc = inc_res.scalar_one_or_none()
            if inc is not None and inc.status.upper() != "RESOLVED":
                raise ValueError("Only resolved reports can be deleted.")

        await session.execute(sa_delete(Evidence).where(Evidence.report_id == report.id))
        await session.delete(report)
        await session.flush()

        if incident_id is not None and inc is not None:
            other_count = (
                await session.execute(
                    select(func.count(CitizenReport.id)).where(
                        CitizenReport.incident_id == incident_id
                    )
                )
            ).scalar() or 0
            if int(other_count) == 0:
                await session.execute(
                    sa_delete(Evidence).where(Evidence.incident_id == incident_id)
                )
                await session.delete(inc)

        await session.commit()
