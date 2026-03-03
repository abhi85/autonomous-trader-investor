from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

INSTRUMENT_OUT_OF_SCOPE_V1 = "INSTRUMENT_OUT_OF_SCOPE_V1"
ALLOWED_V1_EXCHANGES = frozenset({"NSE", "BSE"})
ALLOWED_V1_INSTRUMENT_TYPES = frozenset({"EQ", "ETF"})


@dataclass(frozen=True, slots=True)
class ScopeValidationError(Exception):
    error_code: str
    reason: str
    metadata: Mapping[str, Any]

    def __str__(self) -> str:
        return f"{self.error_code}: {self.reason}"


def canonical_v1_instrument_id(exchange: str, tradingsymbol: str) -> str:
    normalized_exchange = str(exchange).strip().upper()
    normalized_symbol = str(tradingsymbol).strip().upper()
    return f"{normalized_exchange}:{normalized_symbol}"
