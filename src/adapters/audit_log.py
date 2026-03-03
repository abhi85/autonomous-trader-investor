from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Callable


def _utc_timestamp() -> str:
    return datetime.now(tz=timezone.utc).isoformat().replace("+00:00", "Z")


def _payload_hash(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def emit_boundary_deny_event(
    *,
    actor: str,
    payload: dict[str, Any],
    source: str,
    reason: str,
    emit: Callable[[dict[str, Any]], None],
) -> dict[str, Any]:
    """Emit exactly one structured audit event for boundary deny outcomes."""

    event = {
        "event_type": "boundary_deny",
        "actor": actor,
        "payload_hash": _payload_hash(payload),
        "timestamp": _utc_timestamp(),
        "source": source,
        "reason": reason,
    }
    emit(event)
    return event

