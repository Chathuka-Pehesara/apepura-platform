"""Idempotent seed script for Default Roles (DB-002/003) and Road Categories (DB-007) (TASK-009).

Usage:
    python infra/scripts/seed_defaults.py --dry-run
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from typing import Any, Protocol

DEFAULT_ROLES: list[dict[str, str]] = [
    {"code": "ROLE-01", "name": "Guest Visitor"},
    {"code": "ROLE-02", "name": "Registered Citizen"},
    {"code": "ROLE-03", "name": "Community Contributor"},
    {"code": "ROLE-04", "name": "Community Moderator"},
    {"code": "ROLE-05", "name": "Verified Community Representative"},
    {"code": "ROLE-06", "name": "Authority Representative"},
    {"code": "ROLE-07", "name": "Authority Administrator"},
    {"code": "ROLE-08", "name": "Platform Support Administrator"},
    {"code": "ROLE-09", "name": "Platform Super Administrator"},
]

DEFAULT_PERMISSIONS: list[dict[str, str]] = [
    {"code": "incident:read_public", "description": "View public map and anonymized incidents"},
    {"code": "report:submit", "description": "Submit citizen reports and evidence"},
    {"code": "incident:confirm", "description": "Confirm existing incidents and add evidence"},
    {"code": "incident:suggest_duplicate", "description": "Suggest duplicate report merges"},
    {"code": "incident:merge", "description": "Execute duplicate report merges"},
    {"code": "moderation:manage", "description": "Moderate comments and hide abusive content"},
    {"code": "warning:publish", "description": "Publish localized community safety warnings"},
    {"code": "authority:queue_view", "description": "View jurisdiction-scoped authority queues"},
    {"code": "authority:update_progress", "description": "Post official updates and repair proof"},
    {"code": "dossier:approve_hitl", "description": "Approve official dossiers for dispatch"},
    {"code": "incident:close_verified", "description": "Close incident as RESOLVED after verification"},
    {"code": "authority:manage_users", "description": "Manage authority representatives in own org"},
    {"code": "platform:configure_ai", "description": "Manage AI agents, skills, and MCP registry"},
    {"code": "pdpa:execute_erasure", "description": "Execute PDPA data export and erasure"},
]

ROLE_PERMISSION_MAP: dict[str, list[str]] = {
    "ROLE-01": ["incident:read_public"],
    "ROLE-02": ["incident:read_public", "report:submit", "incident:confirm"],
    "ROLE-03": [
        "incident:read_public",
        "report:submit",
        "incident:confirm",
        "incident:suggest_duplicate",
    ],
    "ROLE-04": [
        "incident:read_public",
        "report:submit",
        "incident:confirm",
        "incident:merge",
        "moderation:manage",
        "warning:publish",
        "dossier:approve_hitl",
        "incident:close_verified",
    ],
    "ROLE-05": [
        "incident:read_public",
        "report:submit",
        "incident:confirm",
        "incident:suggest_duplicate",
        "warning:publish",
    ],
    "ROLE-06": [
        "incident:read_public",
        "authority:queue_view",
        "authority:update_progress",
        "warning:publish",
    ],
    "ROLE-07": [
        "incident:read_public",
        "authority:queue_view",
        "authority:update_progress",
        "warning:publish",
        "authority:manage_users",
    ],
    "ROLE-08": [
        "incident:read_public",
        "incident:merge",
        "moderation:manage",
        "warning:publish",
        "authority:queue_view",
        "dossier:approve_hitl",
        "incident:close_verified",
        "authority:manage_users",
        "pdpa:execute_erasure",
    ],
    "ROLE-09": [p["code"] for p in DEFAULT_PERMISSIONS],
}

DEFAULT_CATEGORIES: list[dict[str, Any]] = [
    {
        "code": "ROAD_INFRASTRUCTURE",
        "name_i18n": {
            "en": "Road Infrastructure",
            "si": "මාර්ග යටිතල පහසුකම්",
            "ta": "சாலை உட்கட்டமைப்பு",
        },
        "is_active": True,
        "attribute_schema": {
            "type": "object",
            "properties": {
                "sub_category": {
                    "type": "string",
                    "enum": [
                        "ROAD_POTHOLE",
                        "ROAD_SURFACE_DAMAGE",
                        "ROAD_CRACK",
                        "ROAD_BRIDGE_DAMAGE",
                        "ROAD_DRAINAGE_BLOCKED",
                        "ROAD_FLOODING",
                        "ROAD_SIGN_DAMAGE",
                        "ROAD_PEDESTRIAN_HAZARD",
                    ],
                },
                "lane_blocked": {"type": "boolean"},
                "water_depth_cm": {"type": "integer", "minimum": 0, "maximum": 500},
                "near_school_or_hospital": {"type": "boolean"},
            },
            "required": ["sub_category"],
            "additionalProperties": False,
        },
    }
]


class SeedStore(Protocol):
    """Idempotent persistence protocol for default seed records."""

    def upsert_role(self, code: str, name: str) -> None: ...
    def upsert_permission(self, code: str, description: str) -> None: ...
    def link_role_permission(self, role_code: str, perm_code: str) -> None: ...
    def upsert_category(self, category: dict[str, Any]) -> None: ...


@dataclass
class InMemorySeedStore:
    """In-memory idempotent store for testing seed logic without DB/Docker."""

    roles: dict[str, str] = field(default_factory=dict)
    permissions: dict[str, str] = field(default_factory=dict)
    role_permissions: set[tuple[str, str]] = field(default_factory=set)
    categories: dict[str, dict[str, Any]] = field(default_factory=dict)

    def upsert_role(self, code: str, name: str) -> None:
        self.roles[code] = name

    def upsert_permission(self, code: str, description: str) -> None:
        self.permissions[code] = description

    def link_role_permission(self, role_code: str, perm_code: str) -> None:
        self.role_permissions.add((role_code, perm_code))

    def upsert_category(self, category: dict[str, Any]) -> None:
        self.categories[category["code"]] = category


def seed_defaults(store: SeedStore) -> dict[str, int]:
    """Idempotently seed roles, permissions, role mappings, and default road category."""
    for role in DEFAULT_ROLES:
        store.upsert_role(role["code"], role["name"])

    for perm in DEFAULT_PERMISSIONS:
        store.upsert_permission(perm["code"], perm["description"])

    for role_code, perms in ROLE_PERMISSION_MAP.items():
        for perm_code in perms:
            store.link_role_permission(role_code, perm_code)

    for cat in DEFAULT_CATEGORIES:
        store.upsert_category(cat)

    return {
        "roles": len(DEFAULT_ROLES),
        "permissions": len(DEFAULT_PERMISSIONS),
        "categories": len(DEFAULT_CATEGORIES),
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for seeding defaults."""
    parser = argparse.ArgumentParser(description="Seed default roles and road categories")
    parser.add_argument("--dry-run", action="store_true", help="Validate seed in memory")
    args = parser.parse_args(argv)

    store = InMemorySeedStore()
    counts = seed_defaults(store)
    mode = "DRY_RUN" if args.dry_run else "IN_MEMORY_VALIDATED"
    print(f"[{mode}] Seeded {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
