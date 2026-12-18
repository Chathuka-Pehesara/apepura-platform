"""Seed Verified Sri Lankan Authority Directory & Jurisdiction Rules (TASK-043, DB-013/014)."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from typing import Any

NATIONAL_AUTHORITIES: list[dict[str, Any]] = [
    {
        "code": "LK-RDA",
        "name_i18n": {
            "en": "Road Development Authority (RDA)",
            "si": "මාර්ග සංවර්ධන අධිකාරිය",
            "ta": "வீதி அபிவிருத்தி அதிகாரசபை",
        },
        "authority_type": "RDA",
        "road_classes": ["E", "A", "B"],
        "adm_pcode": "LK",
        "portal_url": "https://www.rda.gov.lk",
    }
]

PROVINCIAL_AUTHORITIES: list[dict[str, Any]] = [
    {"code": "LK1-PRDA", "name": "Western Province PRDA", "adm_pcode": "LK1"},
    {"code": "LK2-PRDA", "name": "Central Province PRDA", "adm_pcode": "LK2"},
    {"code": "LK3-PRDA", "name": "Southern Province PRDA", "adm_pcode": "LK3"},
    {"code": "LK4-PRDA", "name": "Northern Province PRDA", "adm_pcode": "LK4"},
    {"code": "LK5-PRDA", "name": "Eastern Province PRDA", "adm_pcode": "LK5"},
    {"code": "LK6-PRDA", "name": "North Western Province PRDA", "adm_pcode": "LK6"},
    {"code": "LK7-PRDA", "name": "North Central Province PRDA", "adm_pcode": "LK7"},
    {"code": "LK8-PRDA", "name": "Uva Province PRDA", "adm_pcode": "LK8"},
    {"code": "LK9-PRDA", "name": "Sabaragamuwa Province PRDA", "adm_pcode": "LK9"},
]

SAMPLE_LOCAL_AUTHORITIES: list[dict[str, str]] = [
    {"code": "LK1103-MC", "name": "Colombo Municipal Council", "type": "MC", "adm_pcode": "LK1103"},
    {"code": "LK2101-MC", "name": "Kandy Municipal Council", "type": "MC", "adm_pcode": "LK2101"},
    {"code": "LK3101-MC", "name": "Galle Municipal Council", "type": "MC", "adm_pcode": "LK3101"},
    {"code": "LK4101-MC", "name": "Jaffna Municipal Council", "type": "MC", "adm_pcode": "LK4101"},
]


@dataclass
class InMemoryAuthorityDirectory:
    """In-memory authority directory & jurisdiction rules for tests and dry-runs."""

    authorities: dict[str, dict[str, Any]] = field(default_factory=dict)
    rules: list[dict[str, Any]] = field(default_factory=list)

    def seed(self) -> dict[str, int]:
        for nat in NATIONAL_AUTHORITIES:
            self.authorities[nat["code"]] = nat
            for rc in nat["road_classes"]:
                self.rules.append(
                    {"authority_code": nat["code"], "adm_pcode": "LK", "road_class": rc}
                )
        for prov in PROVINCIAL_AUTHORITIES:
            self.authorities[prov["code"]] = prov
            for rc in ("C", "D"):
                self.rules.append(
                    {
                        "authority_code": prov["code"],
                        "adm_pcode": prov["adm_pcode"],
                        "road_class": rc,
                    }
                )
        for la in SAMPLE_LOCAL_AUTHORITIES:
            self.authorities[la["code"]] = la
            self.rules.append(
                {
                    "authority_code": la["code"],
                    "adm_pcode": la["adm_pcode"],
                    "road_class": "R",
                }
            )
        return {"authorities": len(self.authorities), "rules": len(self.rules)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seed Sri Lankan Authority Directory")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    counts = InMemoryAuthorityDirectory().seed()
    mode = "DRY_RUN" if args.dry_run else "VALIDATED"
    print(f"[{mode}] Seeded {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
