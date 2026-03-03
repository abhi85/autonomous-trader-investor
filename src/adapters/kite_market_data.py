from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

UPSTREAM_UNAVAILABLE = "UPSTREAM_UNAVAILABLE"
UPSTREAM_RATE_LIMITED = "UPSTREAM_RATE_LIMITED"


@dataclass(slots=True)
class MarketDataError(Exception):
    error_code: str
    reason: str
    metadata: Mapping[str, Any]

    def __str__(self) -> str:
        return f"{self.error_code}: {self.reason}"


class KiteMarketDataAdapter:
    """Read market data from Kite without adding synthetic fields."""

    def __init__(self, client: Any) -> None:
        self._client = client

    def fetch_quote(self, instrument_id: str) -> dict[str, Any]:
        try:
            return self._client.quote((instrument_id,))
        except Exception as exc:  # noqa: BLE001 - upstream adapters can raise diverse types.
            raise self._map_upstream_error(exc, instrument_id=instrument_id, operation="quote") from exc

    def fetch_tick(self, instrument_id: str) -> dict[str, Any]:
        try:
            return self._client.tick((instrument_id,))
        except Exception as exc:  # noqa: BLE001 - upstream adapters can raise diverse types.
            raise self._map_upstream_error(exc, instrument_id=instrument_id, operation="tick") from exc

    def _map_upstream_error(
        self, exc: Exception, instrument_id: str, operation: str
    ) -> MarketDataError:
        status_code = int(getattr(exc, "status_code", 0) or 0)
        error_code = (
            UPSTREAM_RATE_LIMITED if status_code == 429 else UPSTREAM_UNAVAILABLE
        )

        return MarketDataError(
            error_code=error_code,
            reason=str(exc),
            metadata={
                "upstream_status_code": status_code or None,
                "instrument_id": instrument_id,
                "operation": operation,
                "source": "kite",
            },
        )
