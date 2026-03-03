from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from src.contracts.market_scope import (
    ALLOWED_V1_EXCHANGES,
    ALLOWED_V1_INSTRUMENT_TYPES,
    INSTRUMENT_OUT_OF_SCOPE_V1,
    ScopeValidationError,
    canonical_v1_instrument_id,
)


def is_v1_tradable(exchange: str, instrument_type: str) -> bool:
    normalized_exchange = str(exchange).strip().upper()
    normalized_instrument_type = str(instrument_type).strip().upper()
    return (
        normalized_exchange in ALLOWED_V1_EXCHANGES
        and normalized_instrument_type in ALLOWED_V1_INSTRUMENT_TYPES
    )


def filter_v1_universe(instruments: Iterable[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    allowed: list[Mapping[str, Any]] = []
    for instrument in instruments:
        if is_v1_tradable(
            exchange=str(instrument.get("exchange", "")),
            instrument_type=str(instrument.get("instrument_type", "")),
        ):
            allowed.append(instrument)
    return allowed


def validate_v1_scope(exchange: str, instrument_type: str, tradingsymbol: str) -> str:
    normalized_exchange = str(exchange).strip().upper()
    normalized_instrument_type = str(instrument_type).strip().upper()
    normalized_symbol = str(tradingsymbol).strip().upper()

    if is_v1_tradable(
        exchange=normalized_exchange,
        instrument_type=normalized_instrument_type,
    ):
        return canonical_v1_instrument_id(
            exchange=normalized_exchange,
            tradingsymbol=normalized_symbol,
        )

    raise ScopeValidationError(
        error_code=INSTRUMENT_OUT_OF_SCOPE_V1,
        reason="instrument is outside v1 market scope",
        metadata={
            "exchange": normalized_exchange,
            "instrument_type": normalized_instrument_type,
            "tradingsymbol": normalized_symbol,
        },
    )
