from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping

PAPER_ONLY_V1 = "PAPER_ONLY_V1"


class ExecutionIntent(str, Enum):
    PAPER = "paper"
    LIVE = "live"


@dataclass(slots=True)
class BoundaryError(Exception):
    error_code: str
    reason: str
    metadata: Mapping[str, Any]

    def __str__(self) -> str:
        return f"{self.error_code}: {self.reason}"


def _normalize_intent(intent: ExecutionIntent | str | None) -> ExecutionIntent | None:
    if isinstance(intent, ExecutionIntent):
        return intent

    if intent is None:
        return None

    normalized = str(intent).strip().lower()
    if normalized == ExecutionIntent.PAPER.value:
        return ExecutionIntent.PAPER
    if normalized == ExecutionIntent.LIVE.value:
        return ExecutionIntent.LIVE

    return None


def enforce_paper_only(intent: ExecutionIntent | str | None) -> None:
    """Allow only paper intent, deny all unknown/ambiguous intents (fail-closed)."""

    normalized_intent = _normalize_intent(intent)
    if normalized_intent == ExecutionIntent.PAPER:
        return

    raise BoundaryError(
        error_code=PAPER_ONLY_V1,
        reason="only paper execution is allowed in v1",
        metadata={
            "intent": None if intent is None else str(intent),
            "normalized_intent": (
                normalized_intent.value if normalized_intent is not None else "unknown"
            ),
            "enforced_by": "execution_boundary",
        },
    )
