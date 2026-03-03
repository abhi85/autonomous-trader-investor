# Parity Matrix

## Phase 1: Platform Boundary and Market Scope

This matrix tracks boundary behavior that affects parity guarantees between v1 paper runtime and future live/runtime modes.

| Capability | v1 Behavior | Source Mode | Stable Errors | Notes |
| --- | --- | --- | --- | --- |
| Order execution intent | Deny non-paper intents | simulated | PAPER_ONLY_V1 | Fail-closed boundary gate. |
| Instrument scope | Allow NSE/BSE `EQ` and `ETF` only | simulated | INSTRUMENT_OUT_OF_SCOPE_V1 | Strict scope contract for v1. |
| Market quote/tick retrieval | Strict pass-through from Kite payloads | pass-through | UPSTREAM_UNAVAILABLE | No synthetic price generation in v1. |
| Upstream rate limit | Fail fast on upstream 429 | pass-through | UPSTREAM_RATE_LIMITED | No hidden retries to preserve upstream semantics. |

## Unsupported in v1

- Live execution paths are out of scope and denied by boundary checks.
- Non-v1 segments (derivatives/currencies/commodities) are out of scope.
- Synthetic or inferred market data fields are intentionally not produced.

## Versioning and Change Governance

- Any parity-impacting change to source mode, error codes, or payload envelope requires changelog coverage before merge.
- Error codes are stable API contracts and must remain backward-compatible across patch releases.
- Behavior shifts that change response contracts follow SemVer: breaking contract changes require a major version increment.
