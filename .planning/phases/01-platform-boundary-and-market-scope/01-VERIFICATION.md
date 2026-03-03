---
phase: 01-platform-boundary-and-market-scope
status: gaps_found
verified_on: 2026-03-03
goal: Users can safely operate a paper-only Indian cash-equity system with live-capable adapter boundaries and pass-through market data.
required_ids:
  - PLAT-01
  - PLAT-02
  - PARI-06
inputs_checked:
  - .planning/phases/01-platform-boundary-and-market-scope/01-01-PLAN.md
  - .planning/phases/01-platform-boundary-and-market-scope/01-02-PLAN.md
  - .planning/phases/01-platform-boundary-and-market-scope/01-03-PLAN.md
  - .planning/phases/01-platform-boundary-and-market-scope/01-01-SUMMARY.md
  - .planning/phases/01-platform-boundary-and-market-scope/01-02-SUMMARY.md
  - .planning/phases/01-platform-boundary-and-market-scope/01-03-SUMMARY.md
  - .planning/ROADMAP.md
  - .planning/REQUIREMENTS.md
  - src/
  - tests/
---

# Phase 01 Verification

## Outcome
Phase 01 has strong unit-level coverage and required artifacts, but there are missing runtime integration links for must-have key-link claims. Status is `gaps_found`.

## Test Evidence
- Ran:
  - `pytest tests/domain/test_execution_boundary.py tests/api/test_boundary_errors.py tests/adapters/test_audit_log.py tests/contracts/test_market_scope_contract.py tests/domain/test_market_scope_policy.py tests/adapters/test_kite_market_data.py tests/domain/test_market_data_router.py -q`
- Result:
  - `25 passed in 0.05s`

## Must-Haves Verification (Plan Frontmatter)

### 01-01 (PLAT-01)

#### truths
- PASS: Live and ambiguous execution intents denied in v1.
  - Evidence: `src/domain/execution_boundary.py` (`enforce_paper_only`, `PAPER_ONLY_V1`), `tests/domain/test_execution_boundary.py`
- PASS: Denied execution attempts produce stable machine-readable error codes.
  - Evidence: `src/domain/execution_boundary.py`, `src/api/errors.py`, `tests/api/test_boundary_errors.py`
- GAP: Every deny event is audit-logged with actor/payload_hash/timestamp/source/reason.
  - Evidence found only for emitter behavior itself (`src/adapters/audit_log.py`, `tests/adapters/test_audit_log.py`), not boundary deny path integration.

#### artifacts
- PASS: `src/domain/execution_boundary.py` contains `PAPER_ONLY_V1` and fail-closed deny logic.
- PASS: `src/api/errors.py` provides stable `error_code` payload contract.
- PASS: `src/adapters/audit_log.py` contains `payload_hash` and required structured fields.
- PASS: `tests/domain/test_execution_boundary.py` includes `test_deny_live_intent`.

#### key_links
- PASS: `src/domain/execution_boundary.py` -> `src/api/errors.py` via shared `BoundaryError` / `PAPER_ONLY_V1` contract.
- GAP: `src/domain/execution_boundary.py` -> `src/adapters/audit_log.py` deny-path emission link is not implemented in runtime code (no non-test call site of `emit_boundary_deny_event`).

### 01-02 (PLAT-02)

#### truths
- PASS: Only Indian cash-equity workflows (including ETFs) are tradable in policy contract.
  - Evidence: `src/contracts/market_scope.py`, `src/domain/market_scope_policy.py`, `tests/domain/test_market_scope_policy.py`
- PASS: Unsupported segments return deterministic out-of-scope errors.
  - Evidence: `INSTRUMENT_OUT_OF_SCOPE_V1` and `ScopeValidationError` in contract/policy and tests.
- PARTIAL: Instrument discovery filtering is policy-driven and globally enforced in v1.
  - Evidence for policy API exists (`is_v1_tradable`, `filter_v1_universe`, `validate_v1_scope`), but no non-test production caller usage found in current codebase.

#### artifacts
- PASS: `src/contracts/market_scope.py` contains `INSTRUMENT_OUT_OF_SCOPE_V1`.
- PASS: `src/domain/market_scope_policy.py` contains and uses `NSE`/`BSE` allowlist constants through imported contract.
- PASS: `tests/domain/test_market_scope_policy.py` includes `test_out_of_scope_returns_stable_code`.

#### key_links
- PASS: `src/domain/market_scope_policy.py` -> `src/contracts/market_scope.py` via `INSTRUMENT_OUT_OF_SCOPE_V1` and shared constants/types.
- GAP: Link to discovery/order-validation production callers is not evidenced (functions are defined and tested, but not wired into non-test code paths).

### 01-03 (PARI-06)

#### truths
- PASS: v1 market data is Kite pass-through with no synthetic generation in adapter.
  - Evidence: `src/adapters/kite_market_data.py`, `tests/adapters/test_kite_market_data.py`
- PASS: Upstream outages fail fast with explicit upstream-unavailable errors.
  - Evidence: `_map_upstream_error` mapping non-429 to `UPSTREAM_UNAVAILABLE`.
- PASS: Market payloads include source labeling and freshness metadata.
  - Evidence: `src/domain/market_data_router.py` (`source_type`, `upstream_timestamp`, `received_at`), tests.
- PASS: Parity-impacting behavior is versioned and tracked.
  - Evidence: `src/contracts/parity_matrix.md`, `CHANGELOG.md` (`Unreleased`, SemVer notes).

#### artifacts
- PASS: `src/adapters/kite_market_data.py` contains `UPSTREAM_UNAVAILABLE`.
- PASS: `src/domain/market_data_router.py` contains `source_type` envelope field.
- PASS: `src/contracts/parity_matrix.md` contains `Phase 1` parity section.
- PASS: `CHANGELOG.md` contains `Unreleased` with SemVer/parity entries.

#### key_links
- PARTIAL: Adapter -> router compatibility exists by contract shape (`fetch_quote`/`fetch_tick` to envelope builder), but direct production wiring is not shown in current codebase.
- PASS: Router semantics documented in parity matrix (`pass-through` / `simulated`).
- PASS: Parity matrix governance linked to changelog SemVer policy.

## Requirement ID Accounting
- PLAT-01: PARTIAL PASS
  - Boundary deny contract is implemented and tested.
  - Gap remains on runtime audit emission link from deny boundary path.
- PLAT-02: PARTIAL PASS
  - Scope contract/policy implemented and tested.
  - Gap remains on production caller wiring that proves global enforcement.
- PARI-06: PARTIAL PASS
  - Pass-through adapter/router contracts implemented and tested.
  - Gap remains on proven end-to-end production wiring between adapter and router in non-test flow.

All required IDs are accounted for, but not all are fully closed due to integration evidence gaps.

## Gap Details
1. Missing runtime boundary->audit integration
- Expected: deny decisions trigger structured audit events in runtime path.
- Found: `emit_boundary_deny_event` is only used in tests; no non-test invocation tied to `enforce_paper_only` failures.
- Impact: PLAT-01 "every deny is audit-logged" cannot be confirmed true at system level.

2. Missing production wiring for global market-scope enforcement
- Expected: `is_v1_tradable` / `validate_v1_scope` consumed by discovery and order-validation callers.
- Found: usage only within policy module and tests.
- Impact: PLAT-02 "globally enforced in v1 workflows" not yet evidenced.

3. Missing production wiring evidence for adapter->router runtime path
- Expected: router consumes Kite adapter in live app flow.
- Found: strong unit tests for each component, but no non-test integration path in current codebase.
- Impact: PARI-06 runtime boundary continuity is not fully evidenced end-to-end.
