# Requirements: Autonomous Trader Investor

**Defined:** 2026-03-03
**Core Value:** Deliver a highly realistic, Kite-compatible paper trading and autonomous experimentation platform where users can trust simulated execution behavior before risking real capital.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### API Parity

- [ ] **PARI-01**: User can authenticate through a Kite-like token workflow and obtain access credentials compatible with client integrations.
- [ ] **PARI-02**: User can call Kite-compatible endpoints for instruments, orders, trades, positions, holdings, margins, and funds with behavioral parity.
- [ ] **PARI-03**: User receives API responses with high parity error schema and status-code behavior for common and edge failure modes.
- [ ] **PARI-04**: User can consume websocket market/order update streams with high parity subscription and payload semantics.
- [ ] **PARI-05**: User can use the targeted v1 Kite-compatible endpoint set without endpoint gaps in documented scope.
- [x] **PARI-06**: User can receive live market data, ticks, and quote inputs as pass-through from Zerodha Kite APIs, with no synthetic price generation in v1.

### Execution Simulation

- [ ] **EXEC-01**: User can place market and limit orders in paper mode and see full lifecycle states (open, partial, complete, cancel, reject).
- [ ] **EXEC-02**: User receives realistic simulated fills including slippage, partial fills, and latency effects under market/session constraints.
- [ ] **EXEC-03**: User sees order validation aligned to market hours, holidays, and instrument tradability rules for Indian cash equities.
- [ ] **EXEC-04**: User gets deterministic portfolio and ledger updates after each order event.
- [ ] **EXEC-05**: User gets simulation behavior only for order lifecycle and fills, while market data APIs remain pass-through from Kite.

### Risk Controls

- [ ] **RISK-01**: User can configure hard per-trade risk limits that block orders when violated.
- [ ] **RISK-02**: User can configure daily and portfolio-level exposure limits that halt new risk when breached.
- [ ] **RISK-03**: User can enforce stop-loss policy and max-drawdown kill switch for autonomous execution.
- [ ] **RISK-04**: User can view machine-readable rejection reasons for all risk-blocked orders.

### Data and Backtesting

- [ ] **DATA-01**: User can access historical OHLCV/instrument data for NSE/BSE cash equities required for backtests.
- [ ] **DATA-02**: User can run backtests with point-in-time-safe data handling and reproducible run configuration.
- [ ] **DATA-03**: User can evaluate strategy results against buy-and-hold baseline for the same universe and horizon.
- [ ] **DATA-04**: User can view core backtest metrics including win rate, drawdown, profit factor, and return.

### Strategy Lab

- [ ] **LAB-01**: User can generate candidate strategies via hybrid template mutation and rule synthesis.
- [ ] **LAB-02**: User can run batch experiments across combinations of technical signals and parameters.
- [ ] **LAB-03**: User can identify technical signal combinations with higher predictive probability from experiment outputs.

### Promotion and Autonomous Runtime

- [ ] **AUTO-01**: User can promote a strategy only when it passes gated criteria including buy-and-hold outperformance rule.
- [ ] **AUTO-02**: User can require hard thresholds for drawdown and profit factor in addition to win-rate-led promotion scoring.
- [ ] **AUTO-03**: User can run approved strategies autonomously on a 2-15 day swing horizon in paper mode.
- [ ] **AUTO-04**: User can review decision traces explaining signal inputs, risk checks, and execution actions per autonomous trade.
- [ ] **AUTO-05**: User can configure and execute GTT-based risk controls in autonomous strategies to limit downside exposure.

### GTT Orders

- [ ] **GTT-01**: User can create, list, modify, and cancel GTT orders through Kite-compatible paper APIs.
- [ ] **GTT-02**: User can trigger paper GTT orders based on pass-through market data conditions and convert them into simulated order executions.
- [ ] **GTT-03**: User can audit GTT trigger conditions, trigger events, and resulting simulated executions.

### Platform Scope

- [x] **PLAT-01**: User can operate in paper-only execution mode while the system maintains explicit broker adapter boundaries for future live routing.
- [x] **PLAT-02**: User can use the system for Indian cash equities only in v1.

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Signal Expansion

- **SIGX-01**: User can include fundamental signals as first-class inputs in autonomous decisioning.
- **SIGX-02**: User can include news/event-driven signals as first-class inputs in autonomous decisioning.

### Live Trading

- **LIVE-01**: User can route approved strategies to real-money brokers through production-grade adapters.
- **LIVE-02**: User can execute staged paper-to-live promotions with explicit human approval gates.

### Market Expansion

- **MRKT-01**: User can trade F&O instruments with exchange-specific risk and margin handling.
- **MRKT-02**: User can run strategies across multi-market universes beyond Indian cash equities.

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Live-money order routing in v1 | v1 is focused on safe simulation trust and parity validation first |
| Partial targeted endpoint parity | compatibility contract requires full targeted v1 parity |
| v1 derivatives and global market support | domain complexity would dilute parity and simulation quality |
| One-click auto-go-live from lab results | unsafe for early-stage autonomous governance |
| Tick-perfect simulator claims | unrealistic precision promise without full venue microstructure visibility |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| PARI-01 | Phase 2 | Pending |
| PARI-02 | Phase 2 | Pending |
| PARI-03 | Phase 2 | Pending |
| PARI-04 | Phase 2 | Pending |
| PARI-05 | Phase 2 | Pending |
| PARI-06 | Phase 1 | Complete |
| EXEC-01 | Phase 3 | Pending |
| EXEC-02 | Phase 3 | Pending |
| EXEC-03 | Phase 3 | Pending |
| EXEC-04 | Phase 3 | Pending |
| EXEC-05 | Phase 3 | Pending |
| RISK-01 | Phase 5 | Pending |
| RISK-02 | Phase 5 | Pending |
| RISK-03 | Phase 5 | Pending |
| RISK-04 | Phase 5 | Pending |
| DATA-01 | Phase 6 | Pending |
| DATA-02 | Phase 6 | Pending |
| DATA-03 | Phase 6 | Pending |
| DATA-04 | Phase 6 | Pending |
| LAB-01 | Phase 7 | Pending |
| LAB-02 | Phase 7 | Pending |
| LAB-03 | Phase 7 | Pending |
| AUTO-01 | Phase 8 | Pending |
| AUTO-02 | Phase 8 | Pending |
| AUTO-03 | Phase 8 | Pending |
| AUTO-04 | Phase 8 | Pending |
| AUTO-05 | Phase 8 | Pending |
| GTT-01 | Phase 4 | Pending |
| GTT-02 | Phase 4 | Pending |
| GTT-03 | Phase 4 | Pending |
| PLAT-01 | Phase 1 | Complete |
| PLAT-02 | Phase 1 | Complete |

**Coverage:**
- v1 requirements: 32 total
- Mapped to phases: 32
- Unmapped: 0 ✓

---
*Requirements defined: 2026-03-03*
*Last updated: 2026-03-03 after initial definition*
