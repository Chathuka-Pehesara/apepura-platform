"""TC-030: Verify all 5 non-road category packs load and validate."""

from __future__ import annotations

import json
from pathlib import Path

from app.modules.admin.categories import CategoryDefinition, CategoryRegistryService

CATEGORIES_DIR = Path(__file__).resolve().parents[2] / "config" / "categories"


def test_tc030_all_five_category_packs_valid() -> None:
    files = sorted(CATEGORIES_DIR.glob("*.json"))
    assert len(files) == 5

    registry = CategoryRegistryService()
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        definition = CategoryDefinition.model_validate(data)
        registry.register(definition)

    codes = {c.code for c in registry.list_categories(active_only=False)}
    assert codes == {
        "WASTE_MANAGEMENT",
        "WATER_SUPPLY",
        "STREETLIGHT_ELECTRICITY",
        "ENVIRONMENTAL_ISSUES",
        "PUBLIC_FACILITIES",
    }
    assert registry.validate_attributes("WATER_SUPPLY", {"issue_type": "PIPE_BURST"}).valid is True
