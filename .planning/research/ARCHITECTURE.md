# Architecture Research

**Domain:** Kite-compatible paper brokerage + autonomous swing trading platform (Indian equities)
**Researched:** 2026-03-03
**Confidence:** MEDIUM

## Standard Architecture

### System Overview

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                      Experience & Compatibility Layer                       │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐  │
│  │ Kite REST Facade │  │ Kite WS Facade   │  │ Auth/Session Compatibility│  │
│  │ (endpoint parity)│  │ (ticks + orders) │  │ (token/expiry semantics)  │  │
│  └────────┬─────────┘  └────────┬─────────┘  └────────────┬─────────────┘  │
│           │                     │                         │                │
├───────────┴─────────────────────┴─────────────────────────┴────────────────┤
│                         Trading Domain & Safety Core                        │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────┐  ┌──────────────────────────┐                 │
│  │ Market Replay + Sim OMS │  │ Portfolio & Ledger Core  │                 │
│  │ (fills/slippage/queue)  │  │ (positions/PnL/cash)     │                 │
│  └───────────┬─────────────┘  └───────────┬──────────────┘                 │
│              │                            │                                 │
│  ┌───────────▼─────────────┐  ┌──────────▼──────────────┐                  │
│  │ Risk Engine + Guardrails│  │ Strategy Runtime         │                  │
│  │ (hard limits/kill-switch)| │ (signals → intents)      │                  │
│  └───────────┬─────────────┘  └──────────┬──────────────┘                  │
│              │                            │                                 │
│  ┌───────────▼──────────────────────────────────────────────┐               │
│  │ Orchestrator/Workflow Engine (research, promotion, run) │               │
│  └──────────────────────────────────────────────────────────┘               │
├─────────────────────────────────────────────────────────────────────────────┤
│                          Data, Events, and Analytics                        │
│  ┌────────────────┐ ┌────────────────┐ ┌────────────────┐ ┌──────────────┐ │
│  │ PostgreSQL     │ │ Time-series DB │ │ Object Storage │ │ Event Bus    │ │
│  │ (orders/state) │ │ (bars/ticks)   │ │ (artifacts)    │ │ (async flows)| │
│  └────────────────┘ └────────────────┘ └────────────────┘ └──────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| Kite REST Facade | Byte/behavior parity for API routes, params, status codes, and error contracts | HTTP service with explicit contract tests against Kite schema/behavior |
| Kite WS Facade | Stream quote packets and order updates in Kite-compatible framing | WebSocket gateway with binary/text message encoders |
| Auth/Session Compatibility | Simulate access-token lifecycle and session expiry semantics | Auth service with signed tokens + configurable expiry rules |
| Sim OMS (paper) | Accept/modify/cancel orders, apply market-hours and exchange constraints, produce fills | Domain service with state machine + execution simulator |
| Market Replay Service | Provide deterministic and stochastic replay for backtests/paper execution | Event-driven engine over historical market data |
| Portfolio/Ledger Core | Single source of truth for cash, holdings, realized/unrealized PnL | ACID transactional store (PostgreSQL) |
| Risk Engine | Pre-trade and post-trade hard checks, daily/portfolio limits, kill-switches | Policy engine with deny-by-default + immutable audit trail |
| Strategy Lab | Generate candidate strategies, run backtests, evaluate vs buy-and-hold | Batch jobs + experiment tracker + ranking service |
| Promotion Gate | Enforce objective promotion thresholds to autonomous runtime | Deterministic evaluator service with versioned criteria |
| Autonomous Executor | Convert approved signals to trade intents under strict governance | Workflow worker with idempotent command handling |
| Broker Adapter Boundary | Future live-broker integration without touching strategy/risk core | Port/adapter interface with paper adapter as default |

## Recommended Project Structure

```text
src/
├── apps/
│   ├── kite-http/                # Kite-compatible REST facade
│   ├── kite-ws/                  # Kite-compatible websocket gateway
│   ├── strategist/               # Strategy lab orchestration entrypoints
│   └── trader/                   # Autonomous execution entrypoints
├── domains/
│   ├── orders/                   # Order lifecycle state machine
│   ├── execution/                # Fill/latency/slippage simulation
│   ├── portfolio/                # Positions, ledger, PnL
│   ├── risk/                     # Guardrails, limits, kill-switch policies
│   ├── strategy/                 # Rule grammar, mutation, scoring
│   └── promotion/                # Promotion gate rules + decisions
├── adapters/
│   ├── broker/
│   │   ├── paper/                # v1 paper broker adapter
│   │   └── kite-live/            # future live adapter (disabled in v1)
│   ├── marketdata/               # Ingest/replay providers
│   ├── storage/                  # Postgres/time-series/object-store adapters
│   └── messaging/                # event bus producers/consumers
├── workflows/                    # Long-running jobs (backtest, promotion, swing run)
├── contracts/                    # API schemas, websocket packet contracts, error mappings
├── infra/                        # Migrations, config, deployment specs
└── observability/                # Metrics, tracing, audit event sinks
```

### Structure Rationale

- **`apps/`:** Separate external protocol surfaces from core domain logic so parity work does not leak into strategy/risk internals.
- **`domains/`:** Explicit bounded contexts keep safety-critical modules (`risk`, `promotion`) isolated and testable.
- **`adapters/`:** Enforces live-capable architecture through a broker port while keeping v1 paper-only.
- **`workflows/`:** Long-running asynchronous flows are explicit, resumable, and auditable.
- **`contracts/`:** Compatibility is treated as a first-class artifact (schema + behavior fixtures).

## Architectural Patterns

### Pattern 1: Hexagonal Core with Broker Port

**What:** Domain services depend on abstract ports; paper and live brokers are interchangeable adapters.
**When to use:** Always for order submission/execution and market data ingress/egress.
**Trade-offs:** Slightly more boilerplate now; significantly less rewrite risk when enabling live routing later.

**Example:**
```typescript
export interface BrokerPort {
  placeOrder(cmd: PlaceOrder): Promise<BrokerAck>;
  modifyOrder(cmd: ModifyOrder): Promise<BrokerAck>;
  cancelOrder(cmd: CancelOrder): Promise<BrokerAck>;
}

export class ExecutionService {
  constructor(private broker: BrokerPort, private risk: RiskService) {}

  async submit(cmd: PlaceOrder) {
    this.risk.assertPreTrade(cmd);
    return this.broker.placeOrder(cmd);
  }
}
```

### Pattern 2: Event-Sourced Order Lifecycle + Materialized Views

**What:** Persist immutable order events (requested, accepted, partial_fill, fill, reject, cancel) and build query views.
**When to use:** OMS simulation, audit trails, replay debugging, parity regression tests.
**Trade-offs:** More modeling discipline required; huge gain in debuggability and deterministic replay.

**Example:**
```typescript
type OrderEvent =
  | { type: 'ORDER_PLACED'; orderId: string; at: string }
  | { type: 'ORDER_PARTIAL'; orderId: string; qty: number; price: number; at: string }
  | { type: 'ORDER_COMPLETE'; orderId: string; at: string }
  | { type: 'ORDER_REJECTED'; orderId: string; reason: string; at: string };
```

### Pattern 3: Safety Gate Pipeline (Generate -> Backtest -> Promote -> Execute)

**What:** Each stage has hard pass/fail criteria; only promoted strategy versions can reach executor.
**When to use:** Autonomous trading path and all strategy lifecycle transitions.
**Trade-offs:** Slower iteration than ad hoc deployment; dramatically lower blow-up and overfitting risk.

## Data Flow

### Request Flow

```text
[Client/Kite SDK]
    ↓
[Kite REST/WS Facade]
    ↓
[Auth Check + Contract Validation]
    ↓
[Risk Pre-Trade Checks] → (fail) → [Kite-compatible Error Response]
    ↓
[Sim OMS] → [Execution Simulator] → [Order Events Store]
    ↓
[Portfolio/Ledger Projection Update]
    ↓
[REST response + WS/Postback order update emission]
```

### State Management

```text
[Immutable Events]
    ↓ (projectors)
[Read Models: orders, trades, positions, risk state]
    ↓
[APIs/WS/Strategy Runtime query read models]
    ↓
[New commands produce new events]
```

### Key Data Flows

1. **Market Data Ingest -> Signal Generation:** historical + intraday bars/ticks are normalized, stored, and streamed to strategy runtime.
2. **Strategy Lab Loop:** candidate strategy spec -> backtest -> metrics (win rate, drawdown, PF, alpha vs buy-and-hold) -> ranked artifacts.
3. **Promotion Flow:** ranked result -> promotion gate checks -> signed strategy release -> executor subscription update.
4. **Autonomous Execution Flow:** approved signal -> risk pre-check -> simulated order -> fill events -> portfolio update -> risk post-check.
5. **Parity Validation Flow:** captured Kite behavior fixtures -> replay against facade -> diff report -> contract regressions.

## Suggested Build Order

1. **Compatibility Contracts First**
Define Kite endpoint/websocket/error contracts and golden fixtures before business logic.
2. **Sim OMS + Ledger Core**
Implement deterministic order state machine, fills, and portfolio accounting.
3. **Risk Engine + Kill-Switch Path**
Add hard constraints and guarantee every command passes through risk policies.
4. **Kite REST/WS Facades**
Expose compatibility layer on top of domain core and validate byte/behavior parity.
5. **Backtest Engine + Strategy Lab**
Add strategy generation/mutation, historical simulation, and benchmark comparison.
6. **Promotion Gate + Version Registry**
Enforce objective thresholds before any autonomous deployment.
7. **Autonomous Executor Workflows**
Run paper swing loop with strict gating, idempotency, and operational controls.
8. **Observability + Chaos/Replay Tests**
Add audit dashboards, deterministic replays, latency/failure injection tests.
9. **Live-Ready Adapter Stub (disabled)**
Implement broker abstraction completeness without enabling live-money execution.

## Scaling Considerations

| Scale | Architecture Adjustments |
|-------|--------------------------|
| 0-1k users | Modular monolith + single Postgres + single event bus cluster is sufficient; prioritize correctness and parity testing. |
| 1k-100k users | Split API gateways from core workers, shard market streams by instrument, add read replicas and dedicated backtest worker pools. |
| 100k+ users | Decompose by bounded context (compatibility, execution, strategy), partition order/event stores, and isolate heavy research compute from execution path. |

### Scaling Priorities

1. **First bottleneck:** market data fan-out and websocket throughput; solve with dedicated stream gateway and backpressure controls.
2. **Second bottleneck:** backtesting compute contention with live paper execution; solve with separate compute queues and strict resource isolation.

## Anti-Patterns

### Anti-Pattern 1: Shared Mutable State Across Backtest and Live Paper Runtime

**What people do:** Reuse one mutable portfolio state across research and execution for convenience.
**Why it's wrong:** Causes nondeterministic outcomes, contamination, and unverifiable promotion results.
**Do this instead:** Immutable experiment snapshots + isolated runtime state stores.

### Anti-Pattern 2: Risk Checks as Optional Middleware

**What people do:** Apply risk checks only in selected API routes or strategy code paths.
**Why it's wrong:** Bypass paths emerge quickly (batch jobs, replays, admin flows).
**Do this instead:** Enforce risk policy inside core command handlers as a mandatory invariant.

## Integration Points

### External Services

| Service | Integration Pattern | Notes |
|---------|---------------------|-------|
| Zerodha Kite (reference behavior) | Contract fixtures + parity test harness (not live routing in v1) | Keep behavior snapshots versioned by Kite changelog revision. |
| Market data vendor/feed | Ingest adapter with normalization and quality checks | Preserve raw packets for replay/debug. |
| Notification/alerting | Event subscriber on risk and kill-switch streams | Must be out-of-band; never block order path. |

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| `apps/kite-http` ↔ `domains/orders` | Synchronous API + typed command objects | Compatibility mapping lives only in app layer. |
| `domains/execution` ↔ `domains/portfolio` | Domain events + projection updates | Ensure idempotent consumers for retries. |
| `domains/strategy` ↔ `domains/promotion` | Versioned metrics artifacts | Promotion reads immutable artifacts only. |
| `domains/promotion` ↔ `apps/trader` | Signed strategy release events | Executor ignores unapproved versions. |
| `domains/risk` ↔ all command handlers | In-process policy calls + audit events | Non-bypassable guardrail boundary. |

## Sources

- Kite Connect Orders API: https://kite.trade/docs/connect/v3/orders/
- Kite Connect WebSocket API: https://kite.trade/docs/connect/v3/websocket/
- Kite Connect Postbacks/Webhooks: https://kite.trade/docs/connect/v3/postbacks/
- Kite Connect Changelog: https://kite.trade/docs/connect/v3/changelog/
- Backtrader slippage model docs: https://www.backtrader.com/docu/slippage/slippage/
- Backtrader order lifecycle docs: https://www.backtrader.com/docu/order/
- VectorBT feature docs (vectorized + event-driven backtesting): https://vectorbt.dev/getting-started/features/
- Timescale hypertable docs: https://docs.timescale.com/use-timescale/latest/hypertables/

---
*Architecture research for: autonomous trader investor*
*Researched: 2026-03-03*
