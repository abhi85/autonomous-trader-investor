from __future__ import annotations

import pytest

from src.adapters.kite_market_data import (
    UPSTREAM_RATE_LIMITED,
    UPSTREAM_UNAVAILABLE,
    KiteMarketDataAdapter,
    MarketDataError,
)


class _UpstreamError(Exception):
    def __init__(self, message: str, status_code: int) -> None:
        super().__init__(message)
        self.status_code = status_code


class _FakeKiteClient:
    def __init__(self) -> None:
        self.quote_calls: list[tuple[str, ...]] = []
        self.tick_calls: list[tuple[str, ...]] = []
        self.quote_payload = {
            "NSE:INFY": {"last_price": 1450.2, "timestamp": "2026-03-03T09:15:00Z"}
        }
        self.tick_payload = {"NSE:INFY": {"ltp": 1450.25, "exchange_timestamp": 1710000}}
        self.quote_error: Exception | None = None
        self.tick_error: Exception | None = None

    def quote(self, instruments: tuple[str, ...]) -> dict:
        self.quote_calls.append(instruments)
        if self.quote_error is not None:
            raise self.quote_error
        return self.quote_payload

    def tick(self, instruments: tuple[str, ...]) -> dict:
        self.tick_calls.append(instruments)
        if self.tick_error is not None:
            raise self.tick_error
        return self.tick_payload


def test_quote_passes_through_upstream_payload_without_synthesis() -> None:
    client = _FakeKiteClient()
    adapter = KiteMarketDataAdapter(client=client)

    result = adapter.fetch_quote("NSE:INFY")

    assert result == client.quote_payload
    assert client.quote_calls == [("NSE:INFY",)]


def test_tick_passes_through_upstream_payload_without_synthesis() -> None:
    client = _FakeKiteClient()
    adapter = KiteMarketDataAdapter(client=client)

    result = adapter.fetch_tick("NSE:INFY")

    assert result == client.tick_payload
    assert client.tick_calls == [("NSE:INFY",)]


def test_upstream_outage_maps_to_stable_unavailable_error_contract() -> None:
    client = _FakeKiteClient()
    client.quote_error = _UpstreamError("gateway unavailable", status_code=503)
    adapter = KiteMarketDataAdapter(client=client)

    with pytest.raises(MarketDataError) as exc:
        adapter.fetch_quote("NSE:INFY")

    assert exc.value.error_code == UPSTREAM_UNAVAILABLE
    assert exc.value.metadata["upstream_status_code"] == 503
    assert client.quote_calls == [("NSE:INFY",)]


def test_upstream_rate_limit_maps_to_stable_rate_limited_contract() -> None:
    client = _FakeKiteClient()
    client.quote_error = _UpstreamError("too many requests", status_code=429)
    adapter = KiteMarketDataAdapter(client=client)

    with pytest.raises(MarketDataError) as exc:
        adapter.fetch_quote("NSE:INFY")

    assert exc.value.error_code == UPSTREAM_RATE_LIMITED
    assert exc.value.metadata["upstream_status_code"] == 429
    assert client.quote_calls == [("NSE:INFY",)]


def test_adapter_does_not_retry_when_upstream_fails() -> None:
    client = _FakeKiteClient()
    client.tick_error = _UpstreamError("gateway timeout", status_code=504)
    adapter = KiteMarketDataAdapter(client=client)

    with pytest.raises(MarketDataError):
        adapter.fetch_tick("NSE:INFY")

    assert client.tick_calls == [("NSE:INFY",)]
