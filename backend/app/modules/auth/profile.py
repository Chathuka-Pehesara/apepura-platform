"""User Profile, Privacy Preferences, and Localization (TASK-013, API-005, API-006)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Literal, Protocol

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.rbac import Principal, get_current_principal

SupportedLang = Literal["si", "ta", "en"]

_LOCALIZED_MESSAGES: dict[str, dict[str, str]] = {
    "preferences_updated": {
        "en": "Preferences updated successfully.",
        "si": "මනාපයන් සාර්ථකව යාවත්කාලීන කරන ලදී.",
        "ta": "விருப்பத்தேர்வுகள் வெற்றிகரமாக புதுப்பிக்கப்பட்டன.",
    },
    "profile_loaded": {
        "en": "Profile loaded.",
        "si": "පැතිකඩ පූරණය විය.",
        "ta": "சுயவிவரம் ஏற்றப்பட்டது.",
    },
}


def get_localized_message(key: str, lang: str) -> str:
    """Return a localized UI/API message for si, ta, or en (FR-002, TC-040)."""
    bundle = _LOCALIZED_MESSAGES.get(key, {})
    return bundle.get(lang) or bundle.get("en", key)


class PrivacySettings(BaseModel):
    """Citizen privacy and notification preferences (FR-008, SEC-004)."""

    hide_exact_location: bool = True
    allow_authority_followup_contact: bool = False
    push_notifications_enabled: bool = True
    sms_notifications_enabled: bool = True


class UserProfileResponse(BaseModel):
    """Response schema for API-005 (GET /api/v1/users/me)."""

    id: uuid.UUID
    display_name: str | None = None
    preferred_lang: SupportedLang = "en"
    roles: list[str]
    organization_id: uuid.UUID | None = None
    privacy_settings: PrivacySettings = Field(default_factory=PrivacySettings)
    message: str = "Profile loaded."


class UserPreferencesUpdate(BaseModel):
    """Request schema for API-006 (PATCH /api/v1/users/me/preferences)."""

    preferred_lang: SupportedLang | None = None
    display_name: str | None = Field(default=None, min_length=1, max_length=120)
    privacy_settings: PrivacySettings | None = None


class UserProfileStore(Protocol):
    """Persistence interface for user profiles and preferences."""

    def get_or_init(self, principal: Principal) -> UserProfileResponse:
        """Fetch existing profile or initialize defaults from Principal."""
        ...

    def update_preferences(
        self, principal: Principal, payload: UserPreferencesUpdate
    ) -> UserProfileResponse:
        """Persist updated language, display name, or privacy settings."""
        ...


@dataclass
class InMemoryUserProfileStore:
    """In-memory profile store for unit testing without PostgreSQL."""

    _profiles: dict[uuid.UUID, UserProfileResponse] = field(default_factory=dict)

    def get_or_init(self, principal: Principal) -> UserProfileResponse:
        assert principal.user_id is not None
        existing = self._profiles.get(principal.user_id)
        if existing is not None:
            return existing.model_copy(
                update={"message": get_localized_message("profile_loaded", existing.preferred_lang)}
            )
        profile = UserProfileResponse(
            id=principal.user_id,
            roles=sorted(principal.roles),
            organization_id=principal.organization_id,
            message=get_localized_message("profile_loaded", "en"),
        )
        self._profiles[principal.user_id] = profile
        return profile

    def update_preferences(
        self, principal: Principal, payload: UserPreferencesUpdate
    ) -> UserProfileResponse:
        current = self.get_or_init(principal)
        new_lang: SupportedLang = payload.preferred_lang or current.preferred_lang
        updated = current.model_copy(
            update={
                "preferred_lang": new_lang,
                "display_name": (
                    payload.display_name
                    if payload.display_name is not None
                    else current.display_name
                ),
                "privacy_settings": (
                    payload.privacy_settings
                    if payload.privacy_settings is not None
                    else current.privacy_settings
                ),
                "message": get_localized_message("preferences_updated", new_lang),
            }
        )
        assert principal.user_id is not None
        self._profiles[principal.user_id] = updated
        return updated


router = APIRouter(prefix="/users", tags=["Users"])
_default_profile_store = InMemoryUserProfileStore()


def get_profile_store() -> UserProfileStore:
    """Dependency providing the active UserProfileStore."""
    return _default_profile_store


@router.get(
    "/me",
    response_model=UserProfileResponse,
    summary="Get Current User Profile (API-005)",
)
async def get_my_profile(
    principal: Principal = Depends(get_current_principal),  # noqa: B008
    store: UserProfileStore = Depends(get_profile_store),  # noqa: B008
) -> UserProfileResponse:
    """Return authenticated user's profile and privacy settings (no raw PII)."""
    return store.get_or_init(principal)


@router.patch(
    "/me/preferences",
    response_model=UserProfileResponse,
    summary="Update Language & Privacy Preferences (API-006)",
)
async def update_my_preferences(
    payload: UserPreferencesUpdate,
    principal: Principal = Depends(get_current_principal),  # noqa: B008
    store: UserProfileStore = Depends(get_profile_store),  # noqa: B008
) -> UserProfileResponse:
    """Update preferred_lang (si/ta/en), display_name, and privacy settings."""
    return store.update_preferences(principal, payload)
