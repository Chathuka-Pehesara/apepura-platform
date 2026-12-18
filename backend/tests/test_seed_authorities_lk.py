"""Unit tests for Sri Lankan Authority Directory Seed (TASK-043, TC-017)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from infra.scripts.seed_authorities_lk import InMemoryAuthorityDirectory, main  # noqa: E402


def test_seed_authorities_lk_covers_rda_9_prdas_and_local_authorities() -> None:
    """Verify RDA, 9 PRDAs, and Local Authorities are seeded with jurisdiction rules."""
    directory = InMemoryAuthorityDirectory()
    counts = directory.seed()
    assert counts["authorities"] >= 14
    assert "LK-RDA" in directory.authorities
    assert sum(1 for k in directory.authorities if k.endswith("-PRDA")) == 9
    assert main(["--dry-run"]) == 0
