"""TC-030: Tests for dynamic category registry and attribute validation."""

from __future__ import annotations

from app.modules.admin.categories import (
    CategoryDefinition,
    CategoryFieldRule,
    CategoryRegistryService,
)


def test_tc030_dynamic_category_registers_and_validates() -> None:
    registry = CategoryRegistryService()
    registry.register(
        CategoryDefinition(
            code="WASTE_MANAGEMENT",
            display_name="Garbage & Waste",
            description="Uncollected waste and illegal dumping",
            fields=[
                CategoryFieldRule(
                    name="waste_type",
                    field_type="enum",
                    required=True,
                    enum_values=["HOUSEHOLD", "PLASTIC", "CONSTRUCTION"],
                ),
                CategoryFieldRule(name="days_uncollected", field_type="number", required=False),
            ],
        )
    )

    ok = registry.validate_attributes(
        "WASTE_MANAGEMENT", {"waste_type": "HOUSEHOLD", "days_uncollected": 4}
    )
    assert ok.valid is True
    assert ok.errors == []

    bad = registry.validate_attributes(
        "WASTE_MANAGEMENT", {"waste_type": "INVALID", "extra_field": True}
    )
    assert bad.valid is False
    assert len(bad.errors) == 2
