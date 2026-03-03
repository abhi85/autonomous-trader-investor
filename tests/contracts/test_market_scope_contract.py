from __future__ import annotations

from src.contracts.market_scope import (
    ALLOWED_V1_EXCHANGES,
    ALLOWED_V1_INSTRUMENT_TYPES,
    INSTRUMENT_OUT_OF_SCOPE_V1,
    canonical_v1_instrument_id,
)


def test_v1_scope_constants_are_explicit() -> None:
    assert ALLOWED_V1_EXCHANGES == frozenset({"NSE", "BSE"})
    assert ALLOWED_V1_INSTRUMENT_TYPES == frozenset({"EQ", "ETF"})


def test_out_of_scope_error_code_is_stable() -> None:
    assert INSTRUMENT_OUT_OF_SCOPE_V1 == "INSTRUMENT_OUT_OF_SCOPE_V1"


def test_canonical_identity_is_exchange_and_symbol() -> None:
    canonical_id = canonical_v1_instrument_id(exchange="nse", tradingsymbol=" infy ")
    assert canonical_id == "NSE:INFY"
