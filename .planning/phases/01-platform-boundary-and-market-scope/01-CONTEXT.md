# Phase 1: Platform Boundary and Market Scope - Context

**Gathered:** 2026-03-03
**Status:** Ready for planning

<domain>
## Phase Boundary

Establish paper-only execution boundaries, lock v1 market scope to Indian cash-equity workflows, and define how pass-through Kite market data is surfaced while trade execution remains simulated.

</domain>

<decisions>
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

### Claude's Discretion
- Exact naming format for response source metadata fields.
- Exact structure of the parity matrix artifact and where it is hosted.
- Exact documentation IA (single page vs split pages) as long as versioned parity matrix is present.

</decisions>

<specifics>
## Specific Ideas

- The only simulated layer in v1 is order/trade execution; market prices/ticks/quotes should come from Kite as pass-through.
- GTT remains in roadmap as dedicated Phase 4 and should not expand Phase 1 scope.

</specifics>

<code_context>
## Existing Code Insights

### Reusable Assets
- No application code assets found yet (`README.md` only).

### Established Patterns
- No established implementation patterns yet; this is a greenfield codebase.

### Integration Points
- Initial integration points should be created by this phase (boundary contracts, scope guards, and data-source labeling conventions).

</code_context>

<deferred>
## Deferred Ideas

- Tenant/user-specific market-scope configuration — deferred beyond Phase 1.
- Additional market universes or instrument classes beyond current v1 scope — deferred to future phases.

</deferred>

---
*Phase: 01-platform-boundary-and-market-scope*
*Context gathered: 2026-03-03*
