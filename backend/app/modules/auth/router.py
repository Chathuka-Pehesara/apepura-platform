"""FastAPI router for Authentication Endpoints (API-001..004)."""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException

from app.core.config import get_settings
from app.core.supabase_repo import (
    get_or_create_db_user,
    get_user_credentials,
    upsert_user_with_password,
)
from app.modules.auth.schemas import (
    OtpRequestPayload,
    OtpRequestResponse,
    OtpVerifyPayload,
    PasswordLoginPayload,
    PasswordSetPayload,
    RefreshPayload,
    TokenPairResponse,
)
from app.modules.auth.service import (
    AuthError,
    AuthService,
    ConsoleSmsAdapter,
    InMemoryOtpStore,
    InMemoryPasswordStore,
    InMemoryRefreshTokenStore,
    InMemoryUserAuthRepository,
    JwtService,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Auth"])

_default_otp_store = InMemoryOtpStore()
_default_password_store = InMemoryPasswordStore()
_default_refresh_store = InMemoryRefreshTokenStore()
_default_user_repo = InMemoryUserAuthRepository()
_default_sms = ConsoleSmsAdapter()


def get_auth_service() -> AuthService:
    """Dependency providing AuthService configured from Settings."""
    cfg = get_settings()
    return AuthService(
        otp_store=_default_otp_store,
        refresh_store=_default_refresh_store,
        user_repo=_default_user_repo,
        sms_adapter=_default_sms,
        jwt_service=JwtService(
            secret_key=cfg.jwt_secret_key,
            algorithm=cfg.jwt_algorithm,
            access_expire_minutes=cfg.access_token_expire_minutes,
            refresh_expire_days=cfg.refresh_token_expire_days,
        ),
        otp_secret=cfg.jwt_secret_key,
    )


@router.post(
    "/otp/request",
    response_model=OtpRequestResponse,
    summary="Request OTP (API-001)",
)
async def request_otp(
    payload: OtpRequestPayload,
    service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> OtpRequestResponse:
    """Send a 6-digit OTP via SMS or Email with 3/15m rate limiting."""
    channel: Literal["sms", "email"] = "sms" if payload.phone_e164 else "email"
    try:
        service.request_otp(
            identifier=payload.identifier,
            channel=channel,
            lang=payload.lang,
        )
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return OtpRequestResponse(channel=channel)


@router.post(
    "/otp/verify",
    response_model=TokenPairResponse,
    summary="Verify OTP & Issue JWTs (API-002)",
)
async def verify_otp(
    payload: OtpVerifyPayload,
    service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> TokenPairResponse:
    """Verify OTP (5-attempt lockout) and issue access + rotating refresh tokens."""
    try:
        pair = service.verify_otp(
            identifier=payload.identifier,
            otp_code=payload.otp_code,
            lang=payload.lang,
        )
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    if get_settings().environment != "test":
        try:
            db_user = await get_or_create_db_user(payload.identifier, payload.lang)
            return service._issue_pair(db_user)
        except Exception as exc:
            raise HTTPException(
                status_code=503, detail=f"Database unavailable: {type(exc).__name__}"
            ) from exc
    return pair


@router.post(
    "/refresh",
    response_model=TokenPairResponse,
    summary="Rotate Refresh Token (API-003)",
)
async def refresh_token(
    payload: RefreshPayload,
    service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> TokenPairResponse:
    """Consume refresh token and issue a fresh token pair."""
    try:
        return service.refresh_tokens(payload.refresh_token)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.post(
    "/logout",
    status_code=204,
    summary="Revoke Refresh Token (API-004)",
)
async def logout(
    payload: RefreshPayload,
    service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> None:
    """Revoke refresh token on logout."""
    try:
        service.logout(payload.refresh_token)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.post(
    "/password/set",
    status_code=200,
    summary="Set Account Password After Email Verification",
)
async def set_password(
    payload: PasswordSetPayload,
    service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> dict[str, str]:
    """Store a salted scrypt password hash permanently in Supabase users table."""
    _ = service
    email = payload.email.strip().lower()
    _default_password_store.set_credentials(
        email=email,
        password=payload.password,
        full_name=payload.full_name,
        phone=payload.phone,
    )
    _default_user_repo.get_or_create_citizen(email, "en")
    if get_settings().environment != "test":
        await upsert_user_with_password(
            email=email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
            phone=payload.phone,
        )
    return {"status": "ok", "email": email}


@router.post(
    "/password/login",
    response_model=TokenPairResponse,
    summary="Sign In with Email & Password",
)
async def login_with_password(
    payload: PasswordLoginPayload,
    service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> TokenPairResponse:
    """Authenticate an existing user with email + password against Supabase."""
    email = payload.email.strip().lower()
    if get_settings().environment != "test":
        record = await get_user_credentials(email)
        if record is None or not record[1] or not verify_password(payload.password, record[1]):
            raise HTTPException(status_code=401, detail="Invalid email or password.")
        return service._issue_pair(record[0])
    if not _default_password_store.verify_credentials(email=email, password=payload.password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    user = _default_user_repo.get_or_create_citizen(email, "en")
    saved_name = _default_password_store.get_name(email)
    if saved_name:
        user = user.model_copy(update={"display_name": saved_name})
    return service._issue_pair(user)
