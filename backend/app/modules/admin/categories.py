"""Dynamic Category Form & JSON Schema Validator (TASK-057, API-039, FR-042, ADR-009)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.rbac import Principal, RoleCode, require_roles


class CategoryFieldRule(BaseModel):
    """Lightweight JSON-Schema-like field definition for dynamic categories."""

    name: str
    field_type: str  # "string" | "number" | "boolean" | "enum"
    required: bool = False
    enum_values: list[str] | None = None


class CategoryDefinition(BaseModel):
    """Configurable incident category pack (ADR-009)."""

    code: str
    display_name: str
    description: str
    active: bool = True
    fields: list[CategoryFieldRule] = []


class AttributeValidationRequest(BaseModel):
    """Payload to validate category_attributes JSONB for an incident category."""

    attributes: dict[str, Any]


class AttributeValidationResponse(BaseModel):
    """Validation result for dynamic category attributes."""

    valid: bool
    errors: list[str] = []


@dataclass
class CategoryRegistryService:
    """In-memory dynamic category registry supporting zero-deploy domain expansion."""

    _categories: dict[str, CategoryDefinition] = field(default_factory=dict)

    def register(self, definition: CategoryDefinition) -> CategoryDefinition:
        code = definition.code.strip().upper()
        stored = definition.model_copy(update={"code": code})
        self._categories[code] = stored
        return stored

    def list_categories(self, *, active_only: bool = False) -> list[CategoryDefinition]:
        items = list(self._categories.values())
        return [c for c in items if c.active] if active_only else items

    def get(self, code: str) -> CategoryDefinition:
        normalized = code.strip().upper()
        cat = self._categories.get(normalized)
        if cat is None:
            raise LookupError(f"Unknown category code: {normalized}")
        return cat

    def validate_attributes(
        self, code: str, attributes: dict[str, Any]
    ) -> AttributeValidationResponse:
        cat = self.get(code)
        errors: list[str] = []
        allowed_keys = {f.name for f in cat.fields}

        for extra_key in attributes:
            if extra_key not in allowed_keys:
                errors.append(f"Unexpected attribute: {extra_key}")

        for rule in cat.fields:
            if rule.required and rule.name not in attributes:
                errors.append(f"Missing required attribute: {rule.name}")
                continue
            if rule.name not in attributes:
                continue
            val = attributes[rule.name]
            if rule.field_type == "string" and not isinstance(val, str):
                errors.append(f"Attribute {rule.name} must be a string")
            elif rule.field_type == "number" and (
                isinstance(val, bool) or not isinstance(val, (int, float))
            ):
                errors.append(f"Attribute {rule.name} must be a number")
            elif rule.field_type == "boolean" and not isinstance(val, bool):
                errors.append(f"Attribute {rule.name} must be a boolean")
            elif rule.field_type == "enum":
                if not rule.enum_values or val not in rule.enum_values:
                    errors.append(f"Attribute {rule.name} must be one of {rule.enum_values}")

        return AttributeValidationResponse(valid=len(errors) == 0, errors=errors)


router = APIRouter(prefix="/categories", tags=["Categories"])
_default_registry = CategoryRegistryService()
_ADMIN_GUARD = require_roles(RoleCode.SUPER_ADMIN)


def get_category_registry() -> CategoryRegistryService:
    """Dependency providing CategoryRegistryService."""
    return _default_registry


@router.get("", response_model=list[CategoryDefinition], summary="List Categories (API-039)")
async def list_categories(
    active_only: bool = True,
    service: CategoryRegistryService = Depends(get_category_registry),  # noqa: B008
) -> list[CategoryDefinition]:
    return service.list_categories(active_only=active_only)


@router.post("", response_model=CategoryDefinition, summary="Register Dynamic Category (API-039)")
async def register_category(
    payload: CategoryDefinition,
    principal: Principal = Depends(_ADMIN_GUARD),  # noqa: B008
    service: CategoryRegistryService = Depends(get_category_registry),  # noqa: B008
) -> CategoryDefinition:
    _ = principal
    return service.register(payload)


@router.post(
    "/{category_code}/validate",
    response_model=AttributeValidationResponse,
    summary="Validate Dynamic Category Attributes (API-039)",
)
async def validate_category_attributes(
    category_code: str,
    payload: AttributeValidationRequest,
    service: CategoryRegistryService = Depends(get_category_registry),  # noqa: B008
) -> AttributeValidationResponse:
    try:
        return service.validate_attributes(category_code, payload.attributes)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
