from __future__ import annotations

import pytest

from src.contracts.market_scope import (
    INSTRUMENT_OUT_OF_SCOPE_V1,
    ScopeValidationError,
)
from src.domain.market_scope_policy import (
    filter_v1_universe,
    is_v1_tradable,
    validate_v1_scope,
)


def test_is_v1_tradable_allows_indian_cash_equity_and_etf() -> None:
    assert is_v1_tradable(exchange="NSE", instrument_type="EQ") is True
    assert is_v1_tradable(exchange="bse", instrument_type="etf") is True


def test_is_v1_tradable_denies_out_of_scope_segments() -> None:
    assert is_v1_tradable(exchange="NFO", instrument_type="FUT") is False
    assert is_v1_tradable(exchange="NSE", instrument_type="FUT") is False


def test_filter_v1_universe_keeps_only_tradable_instruments() -> None:
    instruments = [
        {"exchange": "NSE", "instrument_type": "EQ", "tradingsymbol": "INFY"},
        {"exchange": "BSE", "instrument_type": "ETF", "tradingsymbol": "NIFTYBEES"},
        {"exchange": "NFO", "instrument_type": "FUT", "tradingsymbol": "NIFTY24MARFUT"},
    ]

    filtered = filter_v1_universe(instruments)
    assert filtered == [
        {"exchange": "NSE", "instrument_type": "EQ", "tradingsymbol": "INFY"},
        {"exchange": "BSE", "instrument_type": "ETF", "tradingsymbol": "NIFTYBEES"},
    ]


def test_validate_v1_scope_returns_canonical_identity_when_supported() -> None:
    canonical_id = validate_v1_scope(
        exchange="nse",
        instrument_type="eq",
        tradingsymbol=" infy ",
    )

    assert canonical_id == "NSE:INFY"


def test_out_of_scope_returns_stable_code() -> None:
    with pytest.raises(ScopeValidationError) as exc:
        validate_v1_scope(
            exchange="NFO",
            instrument_type="FUT",
            tradingsymbol="NIFTY24MARFUT",
        )

    assert exc.value.error_code == INSTRUMENT_OUT_OF_SCOPE_V1
    assert exc.value.metadata == {
        "exchange": "NFO",
        "instrument_type": "FUT",
        "tradingsymbol": "NIFTY24MARFUT",
    }
