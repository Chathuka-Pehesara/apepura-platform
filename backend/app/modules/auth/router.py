"""FastAPI router for Authentication Endpoints (API-001..004)."""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException

from app.core.config import get_settings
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
        return service.verify_otp(
            identifier=payload.identifier,
            otp_code=payload.otp_code,
            lang=payload.lang,
        )
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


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
    """Store a salted scrypt password hash for the verified email account."""
    _ = service
    email = payload.email.strip().lower()
    _default_password_store.set_credentials(
        email=email,
        password=payload.password,
        full_name=payload.full_name,
        phone=payload.phone,
    )
    _default_user_repo.get_or_create_citizen(email, "en")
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
    """Authenticate an existing user with email + password and issue JWTs."""
    email = payload.email.strip().lower()
    if not _default_password_store.verify_credentials(email=email, password=payload.password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    user = _default_user_repo.get_or_create_citizen(email, "en")
    saved_name = _default_password_store.get_name(email)
    if saved_name:
        user = user.model_copy(update={"display_name": saved_name})
    return service._issue_pair(user)
