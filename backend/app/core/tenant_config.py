"""Multi-Country / Tenant Geo & Language Config Loader (TASK-059, FR-026, NFR-019)."""

from __future__ import annotations

import re

from pydantic import BaseModel


class GeoBoundingBox(BaseModel):
    """WGS84 bounding box for a deployment country/tenant."""

    min_lat: float
    max_lat: float
    min_lng: float
    max_lng: float

    def contains(self, lat: float, lng: float) -> bool:
        return self.min_lat <= lat <= self.max_lat and self.min_lng <= lng <= self.max_lng


class TenantConfig(BaseModel):
    """Deployment-scoped country, administrative, phone, and locale settings."""

    tenant_id: str
    country_code: str
    country_name: str
    default_locale: str
    supported_locales: list[str]
    adm_levels: list[str]
    phone_e164_regex: str
    currency_code: str
    bbox: GeoBoundingBox

    def is_valid_phone(self, phone: str) -> bool:
        return re.fullmatch(self.phone_e164_regex, phone.strip()) is not None


BUILTIN_TENANTS: dict[str, TenantConfig] = {
    "LK": TenantConfig(
        tenant_id="lk-default",
        country_code="LK",
        country_name="Sri Lanka",
        default_locale="en",
        supported_locales=["en", "si", "ta"],
        adm_levels=["Province", "District", "DSD", "GN Division"],
        phone_e164_regex=r"^\+947\d{8}$",
        currency_code="LKR",
        bbox=GeoBoundingBox(min_lat=5.8, max_lat=9.9, min_lng=79.5, max_lng=82.0),
    ),
    "MY": TenantConfig(
        tenant_id="my-sample",
        country_code="MY",
        country_name="Malaysia",
        default_locale="en",
        supported_locales=["en", "ms", "ta", "zh"],
        adm_levels=["State", "District", "Mukim"],
        phone_e164_regex=r"^\+601\d{8,9}$",
        currency_code="MYR",
        bbox=GeoBoundingBox(min_lat=0.8, max_lat=7.4, min_lng=99.6, max_lng=119.3),
    ),
}


def load_tenant_config(country_code: str) -> TenantConfig:
    """Load tenant configuration by ISO-3166-1 alpha-2 country code."""
    key = country_code.strip().upper()
    if key not in BUILTIN_TENANTS:
        raise LookupError(f"Unsupported tenant country code: {key}")
    return BUILTIN_TENANTS[key]
