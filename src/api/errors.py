from __future__ import annotations

from types import MappingProxyType
from typing import Any

from src.domain.execution_boundary import BoundaryError, PAPER_ONLY_V1

BOUNDARY_ERROR_CATALOG = MappingProxyType(
    {
        PAPER_ONLY_V1: {
            "http_status": 403,
            "default_message": "execution denied by paper-only boundary",
        }
    }
)


def build_boundary_error_payload(
    err: BoundaryError, request_id: str | None = None
) -> dict[str, Any]:
    """Build stable machine-readable payload for boundary errors."""

    catalog_entry = BOUNDARY_ERROR_CATALOG.get(err.error_code, {})
    message = err.reason or str(catalog_entry.get("default_message", "boundary deny"))
    payload: dict[str, Any] = {
        "error_code": err.error_code,
        "message": message,
        "metadata": dict(err.metadata),
    }
    if request_id is not None:
        payload["request_id"] = request_id
    return payload

