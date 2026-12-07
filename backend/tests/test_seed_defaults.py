"""Unit tests for idempotent default Roles, Permissions, and Road Categories seed (TASK-009)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from infra.scripts.seed_defaults import (  # noqa: E402
    InMemorySeedStore,
    main,
    seed_defaults,
)


def test_seed_defaults_is_idempotent_on_repeated_runs() -> None:
    """Verify running seed_defaults twice produces identical counts with no duplicates."""
    store = InMemorySeedStore()

    first = seed_defaults(store)
    second = seed_defaults(store)

    assert first == second == {"roles": 9, "permissions": 14, "categories": 1}
    assert len(store.roles) == 9
    assert len(store.permissions) == 14
    assert len(store.categories) == 1
    assert "ROAD_INFRASTRUCTURE" in store.categories
    assert set(store.categories["ROAD_INFRASTRUCTURE"]["name_i18n"].keys()) == {"en", "si", "ta"}
    assert main(["--dry-run"]) == 0
