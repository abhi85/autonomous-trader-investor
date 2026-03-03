# Phase 1: Platform Boundary and Market Scope - Research

**Researched:** 2026-03-03
**Domain:** Paper-only execution boundaries, Indian cash-equity scope enforcement, and Kite pass-through market data contracts
**Confidence:** HIGH

## User Constraints

## Implementation Decisions

### Paper-only boundary behavior
- Any live-order attempt in v1 must be hard-blocked with explicit paper-only error.
- Safeguards are fail-closed: unknown or ambiguous execution routes default to deny.
- All blocked live-intent attempts must generate full audit logs (actor, payload hash, timestamp, source, reason).
- Paper mode visibility preference: keep runtime UX minimally noisy; primary communication is through docs/contracts.

### Market scope rules
- v1 tradable universe is Indian cash market with cash-equity workflows plus ETFs.
- Unsupported instruments (F&O/others) return explicit deterministic out-of-scope errors.
- Instrument discovery endpoints return only v1-supported tradable instruments (filtered output).
- Scope policy is global in v1 (not tenant/user configurable).

### Kite pass-through data contract
- Market data/ticks/quotes are pass-through from Kite in v1; no synthetic price generation.
- On upstream Kite feed outage, fail fast with explicit upstream-unavailable errors (no stale fallback mode).
- Include freshness metadata (upstream timestamp and receive timestamp) in market data responses/events.
- Apply minimal transform policy: preserve Kite payload shape unless compatibility requires normalization.
- Rate-limit behavior for pass-through data should mirror upstream strictly.

### Boundary signaling and compatibility
- Publish a versioned parity matrix for endpoint behavior/support boundaries.
- Include explicit response metadata indicating source type (pass-through vs simulated) where relevant.
- Enforce strict semantic versioning plus changelog for parity-impacting behavior changes.
- Boundary errors must expose stable machine-readable error codes; clients should rely on codes, not message text.

## Claude's Discretion
- Exact naming format for response source metadata fields.
- Exact structure of the parity matrix artifact and where it is hosted.
- Exact documentation IA (single page vs split pages) as long as versioned parity matrix is present.

## Deferred Ideas
- Tenant/user-specific market-scope configuration — deferred beyond Phase 1.
- Additional market universes or instrument classes beyond current v1 scope — deferred to future phases.

## Summary

Phase 1 should establish hard architectural boundaries first, then wire Kite market data through those boundaries without introducing synthetic market behavior. The key design outcome is a routing architecture where execution intent is always classified and denied for live routes in v1, while market data routes are explicitly pass-through and labeled as such in responses/events.

For market scope, the safest implementation is policy-based filtering at the boundary layer, not scattered endpoint-level checks. The policy should be globally enforced for instrument discovery and order validation paths, and should return stable machine-readable out-of-scope errors. This lets future phases add new segments without rewriting every endpoint.

For data parity, use Kite REST and WebSocket contracts as the source of truth, including their limits and missing-key semantics. Build internal adapters that preserve payload shape by default, add explicit freshness metadata, and fail fast on upstream errors. This aligns directly with PLAT-01, PLAT-02, and PARI-06 while preserving a clean upgrade path to live routing later.

**Primary recommendation:** Implement a ports-and-adapters boundary with explicit `ExecutionRouter` and `MarketDataRouter`, enforce fail-closed paper-only policy centrally, and keep Kite payloads pass-through with minimal compatibility normalization.

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python 3.12 | Stable | Runtime for API + data integration | Strong ecosystem for trading, data, and future strategy phases |
| FastAPI | Latest stable | Kite-compatible HTTP API surface | Mature OpenAPI support, explicit request/response modeling |
| Pydantic v2 | Latest stable | Schema validation + contract-safe transformations | Deterministic validation and typed models for parity contracts |
| pykiteconnect | Latest stable | Official Kite client integration | Maintained official SDK; avoids custom protocol drift |
| websockets (or SDK WS client) | Latest stable | Real-time tick stream ingestion | Clean async integration for pass-through streaming |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Redis | Latest stable | Low-latency pub/sub fan-out for websocket clients | If one Kite stream must fan out to many client sessions |
| structlog | Latest stable | Structured audit logs for boundary denies | Required for machine-readable audit events |
| orjson | Latest stable | Fast JSON encoding/decoding | Useful for high-frequency quote payload handling |
| pytest + pytest-asyncio | Latest stable | Contract and async behavior tests | Required for boundary and stream behavior verification |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| FastAPI | Node.js + Fastify + official Node SDK | Node is viable, but Python aligns better with later research/backtest/autonomy phases |
| Redis pub/sub | In-process event bus only | Simpler initially, but weaker scaling and multi-instance behavior |
| Pydantic models | Raw dict passthrough everywhere | Faster to start, but much higher parity regression risk |

**Installation:**

```bash
pip install fastapi uvicorn pydantic kiteconnect websockets structlog orjson redis pytest pytest-asyncio
```

## Architecture Patterns

### Recommended Project Structure

```text
src/
├── api/
│   ├── http/                    # Kite-compatible REST endpoints
│   ├── ws/                      # Client websocket endpoints
│   └── errors.py                # Stable machine-readable error catalog
├── domain/
│   ├── boundary_policy.py       # Paper-only + market-scope policy engine
│   ├── execution_router.py      # Routes order intent; live always denied in v1
│   └── market_data_router.py    # Pass-through market data routing rules
├── adapters/
│   ├── kite_rest.py             # Quote/instrument/historical pass-through
│   ├── kite_ws.py               # Tick stream adapter
│   ├── paper_execution.py       # Simulated execution adapter (stub in phase 1)
│   └── audit_log.py             # Structured audit sink
└── contracts/
    ├── parity_matrix.md         # Versioned parity boundary artifact
    └── schemas.py               # Response/request models
```

### Pattern 1: Fail-Closed Execution Boundary

**What:** All execution requests pass through one classifier that maps route intent to `PAPER_ALLOWED` or `LIVE_DENY`.

**When to use:** Every order/create/modify/cancel path, including internal service calls.

**Example:**

```python
from enum import Enum

class RouteIntent(str, Enum):
    PAPER = "paper"
    LIVE = "live"
    UNKNOWN = "unknown"


def enforce_execution_boundary(intent: RouteIntent) -> None:
    if intent != RouteIntent.PAPER:
        raise BoundaryError(
            code="PAPER_ONLY_V1",
            message="Live routing is disabled in v1",
            meta={"mode": "paper_only", "decision": "deny"},
        )
```

### Pattern 2: Policy-Driven Market Scope Guard

**What:** Enforce allowed market universe via a centralized policy object applied to both discovery and order validation.

**When to use:** Instrument list endpoint, quote subscriptions, and all order pre-checks.

**Example:**

```python
ALLOWED_EXCHANGES = {"NSE", "BSE"}
ALLOWED_INSTRUMENT_TYPES = {"EQ"}  # Validate ETF handling from instrument dump during implementation


def is_v1_tradable(instr: dict) -> bool:
    return (
        instr.get("exchange") in ALLOWED_EXCHANGES
        and instr.get("instrument_type") in ALLOWED_INSTRUMENT_TYPES
    )
```

### Pattern 3: Transparent Pass-Through with Freshness Envelope

**What:** Preserve upstream Kite payload and add non-breaking metadata envelope with receive time + source type.

**When to use:** REST quote endpoints and WS tick forwarding.

**Example:**

```python
from datetime import datetime, timezone


def build_market_payload(upstream_data: dict) -> dict:
    return {
        "data": upstream_data,
        "meta": {
            "source_type": "kite_passthrough",
            "upstream_timestamp": upstream_data.get("timestamp"),
            "received_at": datetime.now(timezone.utc).isoformat(),
        },
    }
```

### Anti-Patterns to Avoid

- **Distributed boundary checks:** Do not sprinkle paper-only logic across handlers. Use a single boundary service.
- **Silent scope drops:** Do not silently filter unsupported instruments in order paths; return explicit stable error codes.
- **Synthetic fallback prices:** Do not backfill stale ticks when Kite is unavailable in v1.
- **Message-string-driven clients:** Do not expect client logic to parse human-readable error text; enforce code-based errors.

## Don't Hand-Roll

- WebSocket binary parsing for Kite tick packets. Use official client libraries where possible.
- Kite auth/session flows and low-level request signing behavior. Use official SDK contracts.
- Semantic versioning semantics. Adopt SemVer rules and changelog discipline as-is.
- Ad-hoc instrument identity keys. Use `exchange + tradingsymbol` as durable key; do not rely on numeric token for uniqueness.

## Common Pitfalls

- **Using `instrument_token` as durable identity (HIGH):** Kite docs warn tokens can be reused (especially derivatives). Use `exchange:tradingsymbol` as canonical identity.
- **Assuming quote keys always exist (HIGH):** Requested symbols may be absent in response maps; check key existence before access.
- **Over-polling quote endpoints (HIGH):** Quote and historical APIs have explicit rate limits; prefer WebSocket for live ticks.
- **Treating instrument dump as realtime (MEDIUM):** Instruments dump is generated once daily, not live.
- **Scope leakage via helper endpoints (MEDIUM):** Scope checks often get skipped on "convenience" endpoints; enforce policy at boundary middleware.
- **Breaking changes without parity trace (MEDIUM):** Unversioned parity changes create client breakage; require parity matrix + changelog updates.

## Code Examples

### Example A: Stable Machine-Readable Boundary Error

```python
from fastapi import HTTPException


def paper_only_error(detail: str = "Live execution is disabled") -> HTTPException:
    return HTTPException(
        status_code=403,
        detail={
            "error_type": "BoundaryException",
            "error_code": "PAPER_ONLY_V1",
            "message": detail,
        },
    )
```

### Example B: Out-of-Scope Instrument Error

```python
def scope_error(exchange: str, instrument_type: str) -> dict:
    return {
        "status": "error",
        "error_type": "ScopeException",
        "error_code": "INSTRUMENT_OUT_OF_SCOPE_V1",
        "message": "Instrument is outside v1 market scope",
        "meta": {"allowed_exchanges": ["NSE", "BSE"], "allowed_types": ["EQ"]},
        "instrument": {"exchange": exchange, "instrument_type": instrument_type},
    }
```

### Example C: Upstream Unavailable Fail-Fast

```python
def upstream_unavailable(source: str = "kite") -> dict:
    return {
        "status": "error",
        "error_type": "UpstreamException",
        "error_code": "UPSTREAM_UNAVAILABLE",
        "message": "Market data source unavailable",
        "meta": {"source_type": f"{source}_passthrough", "fallback": "none"},
    }
```

## Planning Unknowns to Resolve Before Final PLAN.md

- Confirm exact ETF detection rule in Kite instruments dump for v1 scope filters (some feeds encode ETF under equity-like fields).
- Confirm whether response metadata should be top-level `meta` or header-based for strictest parity expectations.
- Decide parity matrix publication location (`contracts/parity_matrix.md` in-repo vs generated docs site) and ownership.
- Define canonical audit log sink (file, DB, or queue) and retention requirements for boundary deny events.
- Define exact boundary error code catalog and freeze policy for backward compatibility.

## Sources

- Kite Connect - Market quotes and instruments: https://kite.trade/docs/connect/v3/market-quotes/
- Kite Connect - WebSocket streaming: https://kite.trade/docs/connect/v3/websocket/
- Kite Connect - Exceptions and errors (including API rate limits): https://kite.trade/docs/connect/v3/exceptions/
- Kite Connect - Libraries and SDKs + API version header: https://kite.trade/docs/connect/v3/sdks/
- Kite Connect - Changelog: https://kite.trade/docs/connect/v3/changelog/
- Semantic Versioning 2.0.0 specification: https://semver.org/

## Confidence by Area

- Kite pass-through and limits: HIGH (official docs)
- Boundary architecture recommendation: HIGH (well-established ports/adapters pattern)
- Scope filtering specifics for ETFs in instruments CSV: MEDIUM (needs quick implementation-time validation on live dump)
- Suggested Python-first stack choice: MEDIUM (strong fit for roadmap, but no existing code constraints yet)
