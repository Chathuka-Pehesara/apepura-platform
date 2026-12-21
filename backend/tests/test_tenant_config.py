"""Tests for multi-country tenant configuration loader (TASK-059)."""

from __future__ import annotations

import pytest

from app.core.tenant_config import load_tenant_config


def test_loads_sri_lanka_and_second_country_tenant() -> None:
    lk = load_tenant_config("LK")
    assert lk.country_code == "LK"
    assert lk.supported_locales == ["en", "si", "ta"]
    assert lk.bbox.contains(6.9271, 79.8612) is True
    assert lk.bbox.contains(3.1390, 101.6869) is False
    assert lk.is_valid_phone("+94771234567") is True
    assert lk.is_valid_phone("+60123456789") is False

    my = load_tenant_config("my")
    assert my.country_code == "MY"
    assert my.bbox.contains(3.1390, 101.6869) is True
    assert my.is_valid_phone("+60123456789") is True

    with pytest.raises(LookupError, match="Unsupported tenant"):
        load_tenant_config("ZZ")
