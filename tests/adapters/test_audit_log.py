from __future__ import annotations

from src.adapters.audit_log import emit_boundary_deny_event


def test_emit_boundary_deny_event_has_required_machine_fields() -> None:
    emitted: list[dict[str, object]] = []

    event = emit_boundary_deny_event(
        actor="strategy-engine",
        payload={"symbol": "INFY", "intent": "live"},
        source="api.orders.submit",
        reason="PAPER_ONLY_V1",
        emit=emitted.append,
    )

    assert event["event_type"] == "boundary_deny"
    assert event["actor"] == "strategy-engine"
    assert event["payload_hash"]
    assert event["timestamp"].endswith("Z")
    assert event["source"] == "api.orders.submit"
    assert event["reason"] == "PAPER_ONLY_V1"
    assert emitted == [event]


def test_emit_boundary_deny_event_emits_exactly_once() -> None:
    call_count = 0

    def _collector(_: dict[str, object]) -> None:
        nonlocal call_count
        call_count += 1

    emit_boundary_deny_event(
        actor="bot",
        payload={"intent": "unknown"},
        source="router",
        reason="PAPER_ONLY_V1",
        emit=_collector,
    )

    assert call_count == 1
