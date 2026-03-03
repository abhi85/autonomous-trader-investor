---
phase: 01-platform-boundary-and-market-scope
plan: 02
subsystem: api
tags: [market-scope, policy, contracts, pytest, kite-compatible]
requires:
  - phase: 01-platform-boundary-and-market-scope
    provides: paper-only execution boundary and stable boundary error contracts from plan 01-01
provides:
  - Canonical v1 market-scope contract constants for exchanges, instrument types, and out-of-scope error code
  - Shared policy entry points for discovery filtering and pre-trade validation
  - Deterministic ScopeValidationError signaling with machine-readable metadata
affects: [instrument-discovery, order-validation, boundary-enforcement]
tech-stack:
  added: []
  patterns:
    - Centralized scope contract consumed by policy layer
    - Explicit allowlist + deterministic deny semantics for unsupported segments
key-files:
  created: []
  modified:
    - src/contracts/market_scope.py
    - src/domain/market_scope_policy.py
    - tests/contracts/test_market_scope_contract.py
    - tests/domain/test_market_scope_policy.py
key-decisions:
  - "Kept v1 market scope as strict allowlists (NSE/BSE + EQ/ETF) in a transport-agnostic contract module."
  - "Validation returns canonical exchange:symbol identity for in-scope instruments and raises ScopeValidationError with INSTRUMENT_OUT_OF_SCOPE_V1 for denied segments."
patterns-established:
  - "Scope contract first: constants and error semantics are defined once and reused across policy callers."
  - "Discovery and hard validation share the same tradability predicate to prevent behavior drift."
requirements-completed: [PLAT-02]
duration: 6 min
completed: 2026-03-03
---

# Phase 01 Plan 02: Market Scope Policy Summary

**Global v1 market-scope contract and policy now enforce Indian cash-equity/ETF-only tradability with deterministic out-of-scope error signaling.**

## Performance

- **Duration:** 6 min
- **Started:** 2026-03-03T08:47:47Z
- **Completed:** 2026-03-03T08:53:47Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments
- Centralized v1 scope constants and stable `INSTRUMENT_OUT_OF_SCOPE_V1` error contract in `src/contracts/market_scope.py`.
- Implemented shared policy entry points (`is_v1_tradable`, `filter_v1_universe`, `validate_v1_scope`) in `src/domain/market_scope_policy.py`.
- Verified deterministic out-of-scope behavior and canonical identity semantics through focused contract/policy test suites.

## Task Commits

Each task was committed atomically:

1. **Task 1: Define v1 market-scope contract constants and error semantics**
   - `24aa418` (test)
   - `bc63b0c` (feat)
2. **Task 2: Implement policy engine for discovery filter and pre-trade validation**
   - `4b208e2` (test)
   - `dc78abb` (feat)

## Files Created/Modified
- `src/contracts/market_scope.py` - Canonical constants, stable out-of-scope code, immutable validation error type, canonical instrument ID helper.
- `src/domain/market_scope_policy.py` - Shared tradability predicate, discovery filter, and deterministic validation path.
- `tests/contracts/test_market_scope_contract.py` - Contract invariants for allowlists, error code, and canonical identity normalization.
- `tests/domain/test_market_scope_policy.py` - Policy behavior coverage for allow/deny decisions, filtering, canonical success path, and deterministic failure metadata.

## Decisions Made
- Chose explicit allowlists in contract constants (`NSE`, `BSE`, `EQ`, `ETF`) to enforce v1 scope fail-closed behavior.
- Standardized denial signaling on `ScopeValidationError` with `INSTRUMENT_OUT_OF_SCOPE_V1` and normalized metadata for machine handling.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan `01-02` is complete and verified; phase is ready to continue with `01-03-PLAN.md`.

## Verification Evidence

- `pytest tests/contracts/test_market_scope_contract.py tests/domain/test_market_scope_policy.py -q`
- Result: `8 passed`

---
*Phase: 01-platform-boundary-and-market-scope*
*Completed: 2026-03-03*

## Self-Check: PASSED
- SUMMARY file exists and all task commits were verified in git history.
