# Roadmap: Autonomous Trader Investor

## Overview

This roadmap delivers a Kite-compatible paper trading platform and autonomous swing-trading workflow in capability-first phases: lock platform boundaries, reach API parity, simulate realistic execution, enforce risk, validate strategies with reproducible data, and run promotion-gated autonomy with full decision traceability.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Platform Boundary and Market Scope** - Establish paper-only broker abstraction and Indian cash-equity scope with pass-through market data boundary.
- [ ] **Phase 2: Kite-Compatible API Parity** - Deliver auth, REST, websocket, and failure-semantics parity for targeted v1 endpoint surface.
- [ ] **Phase 3: Execution Simulation Core** - Provide realistic paper order lifecycle, fill behavior, and deterministic ledger updates.
- [ ] **Phase 4: GTT Order Lifecycle** - Deliver Kite-compatible paper GTT creation, triggering, and auditability.
- [ ] **Phase 5: Hard Risk Governance** - Enforce non-bypassable pre-trade and runtime portfolio risk controls.
- [ ] **Phase 6: Data and Backtesting Integrity** - Provide reproducible, point-in-time-safe backtesting with benchmark comparison.
- [ ] **Phase 7: Strategy Lab Discovery** - Generate and evaluate candidate technical strategies through controlled experiment workflows.
- [ ] **Phase 8: Promotion-Gated Autonomous Runtime** - Run approved swing strategies autonomously in paper mode with explainable decisions.

## Phase Details

### Phase 1: Platform Boundary and Market Scope
**Goal**: Users can safely operate a paper-only Indian cash-equity system with live-capable adapter boundaries and pass-through market data.
**Depends on**: Nothing (first phase)
**Requirements**: PLAT-01, PLAT-02, PARI-06
**Success Criteria** (what must be TRUE):
  1. User can run the platform in paper-only execution mode without any live order route path exposed.
  2. User can see Indian cash equities as the only tradable market universe in v1 workflows and validations.
  3. User can receive market ticks/quotes as pass-through Kite data while execution remains simulated.
**Plans**: TBD

### Phase 2: Kite-Compatible API Parity
**Goal**: Users can integrate existing Kite-oriented clients against a high-parity paper API surface.
**Depends on**: Phase 1
**Requirements**: PARI-01, PARI-02, PARI-03, PARI-04, PARI-05
**Success Criteria** (what must be TRUE):
  1. User can complete Kite-like token authentication and obtain credentials accepted by integration clients.
  2. User can call targeted v1 endpoints (instruments, orders, trades, positions, holdings, margins, funds) with compatible request/response behavior.
  3. User receives error payloads and status codes that match documented Kite-compatible semantics for common and edge failures.
  4. User can subscribe to websocket market/order updates with expected channel behavior and payload structure.
**Plans**: TBD

### Phase 3: Execution Simulation Core
**Goal**: Users can place paper orders and trust lifecycle transitions, fills, and account state consistency.
**Depends on**: Phase 2
**Requirements**: EXEC-01, EXEC-02, EXEC-03, EXEC-04, EXEC-05
**Success Criteria** (what must be TRUE):
  1. User can place market and limit orders and observe full lifecycle states including partial, complete, cancel, and reject.
  2. User sees realistic simulated fills with slippage, latency, and partial-fill behavior bounded by market/session rules.
  3. User receives exchange-calendar-aligned validation for market hours, holidays, and tradability restrictions.
  4. User sees deterministic portfolio and ledger state transitions after every order event.
**Plans**: TBD

### Phase 4: GTT Order Lifecycle
**Goal**: Users can manage and audit GTT orders in paper mode with trigger-to-execution continuity.
**Depends on**: Phase 2, Phase 3
**Requirements**: GTT-01, GTT-02, GTT-03
**Success Criteria** (what must be TRUE):
  1. User can create, list, modify, and cancel GTT orders through Kite-compatible paper APIs.
  2. User can observe GTT conditions triggering from pass-through market data and resulting conversion into simulated orders.
  3. User can inspect trigger conditions, trigger events, and final simulated execution records for each GTT order.
**Plans**: TBD

### Phase 5: Hard Risk Governance
**Goal**: Users can enforce strict autonomous risk limits with machine-readable, non-bypassable controls.
**Depends on**: Phase 3, Phase 4
**Requirements**: RISK-01, RISK-02, RISK-03, RISK-04
**Success Criteria** (what must be TRUE):
  1. User can configure per-trade risk limits and observe blocking behavior when an order breaches configured thresholds.
  2. User can configure daily and portfolio-level exposure caps that halt new risk once breached.
  3. User can enforce stop-loss policy and max-drawdown kill-switch behavior during autonomous execution.
  4. User can consume machine-readable rejection reasons for every risk-blocked order.
**Plans**: TBD

### Phase 6: Data and Backtesting Integrity
**Goal**: Users can run trustworthy, reproducible backtests on Indian cash-equity data and compare against benchmark.
**Depends on**: Phase 1
**Requirements**: DATA-01, DATA-02, DATA-03, DATA-04
**Success Criteria** (what must be TRUE):
  1. User can fetch required historical OHLCV and instrument data for NSE/BSE cash equities used in backtests.
  2. User can execute backtests with point-in-time-safe data handling and reproducible run configuration.
  3. User can compare each strategy result against buy-and-hold for matching universe and horizon.
  4. User can view win rate, drawdown, profit factor, and return metrics for each backtest run.
**Plans**: TBD

### Phase 7: Strategy Lab Discovery
**Goal**: Users can generate, run, and analyze candidate technical strategies at scale.
**Depends on**: Phase 6
**Requirements**: LAB-01, LAB-02, LAB-03
**Success Criteria** (what must be TRUE):
  1. User can generate candidate strategies using hybrid template mutation and rule synthesis.
  2. User can run batch experiments across technical signal and parameter combinations.
  3. User can identify higher-probability technical signal combinations from experiment outputs.
**Plans**: TBD

### Phase 8: Promotion-Gated Autonomous Runtime
**Goal**: Users can run approved strategies autonomously in paper mode only after passing strict promotion gates.
**Depends on**: Phase 3, Phase 4, Phase 5, Phase 6, Phase 7
**Requirements**: AUTO-01, AUTO-02, AUTO-03, AUTO-04, AUTO-05
**Success Criteria** (what must be TRUE):
  1. User can promote strategies only when they satisfy gated rules including buy-and-hold outperformance.
  2. User can enforce hard drawdown and profit-factor thresholds in addition to win-rate-led promotion scoring.
  3. User can run approved strategies autonomously on a 2-15 day swing horizon in paper mode.
  4. User can inspect per-trade decision traces covering signals, risk checks, and execution actions.
  5. User can configure and execute GTT-based downside controls within autonomous strategy runtime.
**Plans**: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7 -> 8

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Platform Boundary and Market Scope | 3/3 | Complete | 2026-03-03 |
| 2. Kite-Compatible API Parity | 0/TBD | Not started | - |
| 3. Execution Simulation Core | 0/TBD | Not started | - |
| 4. GTT Order Lifecycle | 0/TBD | Not started | - |
| 5. Hard Risk Governance | 0/TBD | Not started | - |
| 6. Data and Backtesting Integrity | 0/TBD | Not started | - |
| 7. Strategy Lab Discovery | 0/TBD | Not started | - |
| 8. Promotion-Gated Autonomous Runtime | 0/TBD | Not started | - |
