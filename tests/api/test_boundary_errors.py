from __future__ import annotations

from src.api.errors import build_boundary_error_payload
from src.domain.execution_boundary import BoundaryError, PAPER_ONLY_V1


def test_boundary_error_payload_exposes_stable_error_code() -> None:
    err = BoundaryError(
        error_code=PAPER_ONLY_V1,
        reason="any message is non-contractual",
        metadata={"intent": "live"},
    )

    payload = build_boundary_error_payload(err)

    assert payload["error_code"] == PAPER_ONLY_V1


def test_boundary_error_payload_shape_is_deterministic() -> None:
    err = BoundaryError(
        error_code=PAPER_ONLY_V1,
        reason="denied",
        metadata={"intent": "live", "source": "api"},
    )

    payload = build_boundary_error_payload(err, request_id="req-123")

    assert payload == {
        "error_code": PAPER_ONLY_V1,
        "message": "denied",
        "metadata": {"intent": "live", "source": "api"},
        "request_id": "req-123",
    }
