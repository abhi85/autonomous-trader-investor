from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Callable

PASS_THROUGH_SOURCE_TYPE = "pass-through"
SIMULATED_SOURCE_TYPE = "simulated"
SUPPORTED_SOURCE_TYPES = {PASS_THROUGH_SOURCE_TYPE, SIMULATED_SOURCE_TYPE}


class MarketDataRouter:
    """Attach provenance/freshness metadata to adapter market-data payloads."""

    def __init__(
        self,
        adapter: Any,
        source_type: str = PASS_THROUGH_SOURCE_TYPE,
        now_provider: Callable[[], datetime] | None = None,
    ) -> None:
        if source_type not in SUPPORTED_SOURCE_TYPES:
            raise ValueError(f"unsupported source_type: {source_type}")
        self._adapter = adapter
        self._source_type = source_type
        self._now_provider = now_provider or (lambda: datetime.now(UTC))

    def get_quote(self, instrument_id: str) -> dict[str, Any]:
        payload = self._adapter.fetch_quote(instrument_id)
        return self._build_envelope(payload)

    def get_tick(self, instrument_id: str) -> dict[str, Any]:
        payload = self._adapter.fetch_tick(instrument_id)
        return self._build_envelope(payload)

    def _build_envelope(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "source_type": self._source_type,
            "upstream_timestamp": _extract_upstream_timestamp(payload),
            "received_at": _to_zulu(self._now_provider()),
            "payload": payload,
        }


def _extract_upstream_timestamp(payload: dict[str, Any]) -> str | int | float | None:
    if not payload:
        return None

    first = next(iter(payload.values()))
    if not isinstance(first, dict):
        return None

    if "timestamp" in first:
        return first["timestamp"]
    if "exchange_timestamp" in first:
        return first["exchange_timestamp"]
    return None


def _to_zulu(value: datetime) -> str:
    normalized = value.astimezone(UTC).replace(microsecond=0)
    return normalized.isoformat().replace("+00:00", "Z")
