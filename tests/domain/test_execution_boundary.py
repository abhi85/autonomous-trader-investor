from __future__ import annotations

import pytest

from src.domain.execution_boundary import (
    BoundaryError,
    ExecutionIntent,
    enforce_paper_only,
)


def test_allow_paper_intent() -> None:
    assert enforce_paper_only(ExecutionIntent.PAPER) is None


def test_deny_live_intent() -> None:
    with pytest.raises(BoundaryError) as exc:
        enforce_paper_only(ExecutionIntent.LIVE)

    assert exc.value.error_code == "PAPER_ONLY_V1"
    assert exc.value.metadata == {
        "intent": "ExecutionIntent.LIVE",
        "normalized_intent": "live",
        "enforced_by": "execution_boundary",
    }


def test_deny_unknown_intent_fail_closed() -> None:
    with pytest.raises(BoundaryError) as exc:
        enforce_paper_only("AMBIGUOUS")

    assert exc.value.error_code == "PAPER_ONLY_V1"
    assert exc.value.metadata == {
        "intent": "AMBIGUOUS",
        "normalized_intent": "unknown",
        "enforced_by": "execution_boundary",
    }
