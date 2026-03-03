from __future__ import annotations

from datetime import datetime, timezone

import pytest

from src.domain.market_data_router import (
    PASS_THROUGH_SOURCE_TYPE,
    SIMULATED_SOURCE_TYPE,
    MarketDataRouter,
)


class _FakeAdapter:
    def __init__(self) -> None:
        self.quote_payload = {
            "NSE:INFY": {"last_price": 1450.2, "timestamp": "2026-03-03T09:15:00Z"}
        }
        self.tick_payload = {"NSE:INFY": {"ltp": 1450.25, "exchange_timestamp": 1710000}}
        self.quote_calls: list[str] = []
        self.tick_calls: list[str] = []

    def fetch_quote(self, instrument_id: str) -> dict:
        self.quote_calls.append(instrument_id)
        return self.quote_payload

    def fetch_tick(self, instrument_id: str) -> dict:
        self.tick_calls.append(instrument_id)
        return self.tick_payload


def test_quote_envelope_includes_source_and_freshness_metadata() -> None:
    adapter = _FakeAdapter()
    now = datetime(2026, 3, 3, 9, 15, 30, tzinfo=timezone.utc)
    router = MarketDataRouter(adapter=adapter, now_provider=lambda: now)

    result = router.get_quote("NSE:INFY")

    assert result["source_type"] == PASS_THROUGH_SOURCE_TYPE
    assert result["upstream_timestamp"] == "2026-03-03T09:15:00Z"
    assert result["received_at"] == "2026-03-03T09:15:30Z"
    assert result["payload"] == adapter.quote_payload
    assert adapter.quote_calls == ["NSE:INFY"]


def test_tick_envelope_includes_source_and_freshness_metadata() -> None:
    adapter = _FakeAdapter()
    now = datetime(2026, 3, 3, 9, 15, 45, tzinfo=timezone.utc)
    router = MarketDataRouter(adapter=adapter, now_provider=lambda: now)

    result = router.get_tick("NSE:INFY")

    assert result["source_type"] == PASS_THROUGH_SOURCE_TYPE
    assert result["upstream_timestamp"] == 1710000
    assert result["received_at"] == "2026-03-03T09:15:45Z"
    assert result["payload"] == adapter.tick_payload
    assert adapter.tick_calls == ["NSE:INFY"]


def test_router_uses_explicit_simulated_source_label_when_requested() -> None:
    adapter = _FakeAdapter()
    router = MarketDataRouter(
        adapter=adapter,
        source_type=SIMULATED_SOURCE_TYPE,
        now_provider=lambda: datetime(2026, 3, 3, 9, 16, tzinfo=timezone.utc),
    )

    result = router.get_quote("NSE:INFY")

    assert result["source_type"] == SIMULATED_SOURCE_TYPE


def test_router_sets_none_upstream_timestamp_when_upstream_has_no_timestamp() -> None:
    adapter = _FakeAdapter()
    adapter.quote_payload = {"NSE:INFY": {"last_price": 1450.2}}
    router = MarketDataRouter(
        adapter=adapter,
        now_provider=lambda: datetime(2026, 3, 3, 9, 16, tzinfo=timezone.utc),
    )

    result = router.get_quote("NSE:INFY")

    assert result["upstream_timestamp"] is None


def test_source_type_must_be_supported() -> None:
    with pytest.raises(ValueError, match="unsupported source_type"):
        MarketDataRouter(adapter=_FakeAdapter(), source_type="vendor-foo")
