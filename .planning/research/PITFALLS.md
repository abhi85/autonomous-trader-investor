# Pitfalls Research

**Domain:** Kite-compatible paper-trading parity + autonomous strategy/backtest pipeline (Indian cash equities)
**Researched:** 2026-03-03
**Confidence:** HIGH

## Critical Pitfalls

### Pitfall 1: Broker Event-Semantics Drift (Paper vs Kite)

**What goes wrong:**
Paper system appears API-compatible, but order state transitions, websocket/postback timing, and error payload semantics differ from real Kite behavior; strategies pass in paper and fail when integrated with real broker semantics.

**Why it happens:**
Teams match endpoint shapes but not lifecycle behavior (intermediate states, duplicate updates, out-of-order events, auth/session edge-cases).

**How to avoid:**
Build a parity contract suite from recorded real broker interactions: HTTP responses, websocket frames, postbacks, status transitions, and error codes. Replay traces in CI and fail on semantic deltas (not just JSON schema deltas). Keep parity tests versioned per API doc changes.

**Warning signs:**
- High rate of "works in paper, breaks in broker sandbox/live" incidents.
- Frequent client-side patches for order-state handling.
- Differences in final order books after identical request sequences.

**Phase to address:**
Phase 1 - API Parity Contract + Replay Harness

---

### Pitfall 2: Time/Session Calendar Mismatch

**What goes wrong:**
Backtests and paper execution trade when real market would not, or use wrong session boundaries (pre-open/regular/close), producing impossible fills and timing artifacts.

**Why it happens:**
Using naive daily calendars, UTC-only assumptions, or static market-hour constants without exchange session nuance and holiday/exception handling.

**How to avoid:**
Implement exchange-calendar service (NSE/BSE sessions, holidays, special sessions, timezone normalization to Asia/Kolkata). Enforce session checks at both strategy-signal time and execution time. Add deterministic clock abstraction and boundary tests (open/close/pre-open transitions).

**Warning signs:**
- Trades timestamped outside allowed NSE/BSE cash sessions.
- Strategy PnL sensitivity to timezone conversion code changes.
- Inconsistent behavior around session open/close edges.

**Phase to address:**
Phase 1 - Market Calendar & Time Semantics

---

### Pitfall 3: Unrealistic Fill/Microstructure Model

**What goes wrong:**
Paper fills are too optimistic (instant full fills, zero queue effects), causing inflated win-rate, lower drawdowns, and false confidence in autonomous trading.

**Why it happens:**
Simulators stop at LTP-based fills and ignore spread, queue priority, partial fills, latency, auction behavior, and liquidity constraints.

**How to avoid:**
Model execution with configurable slippage, queue delay, partial-fill logic, latency distributions, and "no-fill" paths. Calibrate simulator parameters against observed broker/exchange behavior, then continuously re-calibrate with drift alerts.

**Warning signs:**
- Fill rate near 100% for passive orders in volatile names.
- Backtest-to-paper slippage gap near zero while live references show larger costs.
- Strategy ranking flips when realistic cost model is enabled.

**Phase to address:**
Phase 2 - Execution Simulator Fidelity + Calibration

---

### Pitfall 4: Look-Ahead Leakage in Strategy Features

**What goes wrong:**
Backtests use future information (directly or via preprocessing leakage), creating unrealistically high Sharpe/win-rate that collapses in forward tests.

**Why it happens:**
Point-in-time discipline is not enforced; feature pipelines use fully materialized dataframes, revised data, or wrong effective timestamps.

**How to avoid:**
Adopt strict event-time architecture: point-in-time datasets only, lagged feature materialization, and automated leakage tests (shift/integrity checks, future-row mutation tests, forward-only simulation). Block promotion when leakage tests fail.

**Warning signs:**
- Very high in-sample metrics with abrupt out-of-sample collapse.
- Results change materially when tiny timestamp lags are introduced.
- Strategy depends on data fields unavailable at decision time.

**Phase to address:**
Phase 3 - Data Pipeline Integrity & Leakage Testing

---

### Pitfall 5: Survivorship/Corporate-Action Contamination

**What goes wrong:**
Historical results are biased because delisted symbols, symbol changes, splits/dividends, or universe membership history are handled incorrectly.

**Why it happens:**
Teams backtest on current symbol universes and adjusted series without preserving decision-time reality and tradability constraints.

**How to avoid:**
Maintain point-in-time universe snapshots and corporate-action-aware pricing pipeline. Include delisted/merged securities in historical universes. Validate with "known event" regression tests (split/dividend windows).

**Warning signs:**
- Performance degrades sharply when delisted names are added.
- Sudden unexplained jumps around split/dividend dates.
- Universe selection relies on present-day constituent lists.

**Phase to address:**
Phase 3 - Historical Data Correctness & Universe Construction

---

### Pitfall 6: Strategy-Lab Multiple-Testing Overfit

**What goes wrong:**
Autonomous strategy generator finds many apparently strong candidates, but selected strategies fail quickly because search process overfits to historical noise.

**Why it happens:**
Large hypothesis search space with weak statistical correction, insufficient out-of-sample separation, and metric gaming (single-objective optimization).

**How to avoid:**
Use nested validation: train/validation/test + walk-forward windows + combinatorial checks for overfitting probability. Track trial count and apply overfit-aware selection gates (stability, turnover, cost robustness, drawdown constraints), not raw return ranking.

**Warning signs:**
- Candidate quality drops as soon as evaluation window shifts.
- Best strategy changes drastically across nearby periods.
- Performance correlates with number of tried variants.

**Phase to address:**
Phase 4 - Strategy Lab Governance & Statistical Validation

---

### Pitfall 7: Non-Deterministic Autonomous Execution State

**What goes wrong:**
Order intent, broker acknowledgements, and internal portfolio state diverge (duplicate orders, missed cancels, stale positions), leading to uncontrolled risk.

**Why it happens:**
No idempotency keys, weak event sourcing, and unreliable reconciliation between command side and broker/event side.

**How to avoid:**
Implement idempotent order command model, append-only event log, deterministic state reducer, and periodic reconciliation loops (positions/orders/cash). Add automated incident playbooks for mismatch states.

**Warning signs:**
- Position mismatch between internal ledger and broker snapshots.
- Duplicate order IDs for one strategy intent.
- Manual interventions needed to restore state consistency.

**Phase to address:**
Phase 5 - Autonomous Runtime Reliability & Reconciliation

---

### Pitfall 8: Risk Controls as Soft Policies Instead of Hard Gates

**What goes wrong:**
Risk rules exist in code/config but are bypassed under edge conditions (restarts, stale market data, async races), allowing oversized or runaway exposure.

**Why it happens:**
Risk checks are advisory and distributed across services without one final enforceable pre-trade gate and kill-switch authority.

**How to avoid:**
Centralize hard pre-trade risk gate (per-trade/day/portfolio limits), drawdown kill-switch, and fail-closed behavior. Require explicit recovery workflow after kill-switch. Verify with chaos tests and restart scenarios.

**Warning signs:**
- Exposure spikes despite configured limits.
- Orders accepted during stale-data or degraded-state events.
- Kill-switch exists but is rarely tested in drills.

**Phase to address:**
Phase 5 - Risk Engine Hardening & Operational Controls

---

## Technical Debt Patterns

Shortcuts that seem reasonable but create long-term problems.

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| Mocking fills as instant full fills | Fast demo velocity | Invalid strategy ranking, expensive rework in simulator and risk layers | Only for week-1 UI/API smoke tests |
| Ignoring point-in-time data constraints | Faster dataset build | Hidden leakage; invalid research lineage | Never for promotion-grade backtests |
| No event-sourced ledger (state from latest DB rows only) | Simple implementation | Impossible forensic replay and reconciliation drift | Only for throwaway prototypes |
| Loose parity checks (schema-only) | Lower test complexity | Behavioral drift undetected until late | Never for public API parity claim |

## Integration Gotchas

Common mistakes when connecting to external services.

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| Kite HTTP APIs | Polling quotes/historical endpoints for pseudo-realtime | Use websocket streaming for live updates; reserve HTTP for control-plane and backfill |
| Kite auth/session | Treating token lifecycle as static and not expiry-aware | Build explicit session lifecycle handling and expiry alarms; rotate/re-auth safely |
| Websocket + postbacks | Assuming exactly-once ordered events | Treat as at-least-once async events; dedupe by ids + timestamps and reconcile with orderbook |
| Exchange calendars | Hardcoding simple weekday windows | Use exchange-defined session calendar and explicit holiday/special-session feeds |

## Performance Traps

Patterns that work at small scale but fail as usage grows.

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| Per-strategy full-data recomputation | Research queue backlog, long iteration cycles | Feature store + incremental computation + caching by (symbol, interval, window) | ~100+ strategy variants/day on multi-year minute data |
| Single-threaded event processing for all users | Latency spikes and missed decision windows | Partition by account/strategy with ordered per-key streams | ~50+ concurrent autonomous accounts |
| Backtest DB without partitioning | Slow joins/scans for walk-forward runs | Partition by symbol/date and precompute common aggregates | Multi-year minute bars across broad NSE universe |

## Security Mistakes

Domain-specific security issues beyond general web security.

| Mistake | Risk | Prevention |
|---------|------|------------|
| Storing broker tokens in plaintext logs/env dumps | Account compromise and unauthorized trading | Secret manager + log redaction + short-lived token handling |
| Unsigned webhook/postback ingestion | Forged order events corrupt runtime state | Verify checksums/signatures and reject unverifiable payloads |
| No immutable audit trail for autonomous actions | Inability to prove/control behavior during incidents | Append-only audit log with tamper-evident retention |

## UX Pitfalls

Common user experience mistakes in this domain.

| Pitfall | User Impact | Better Approach |
|---------|-------------|-----------------|
| Presenting paper PnL without realism confidence bands | Users trust overstated performance | Show modeled cost assumptions, fill realism score, and sensitivity ranges |
| Hiding promotion-gate reasons | Users cannot debug why strategy is blocked | Expose pass/fail per gate (drawdown, profit factor, stability, turnover) |
| No explicit simulation-vs-live parity status | Users misinterpret readiness | Display parity test coverage and latest replay pass timestamp |

## "Looks Done But Isn't" Checklist

Things that appear complete but are missing critical pieces.

- [ ] **API parity:** Often missing behavioral parity — verify trace replay for errors, ordering, and lifecycle states.
- [ ] **Backtests:** Often missing leakage/survivorship checks — verify point-in-time and delisted-symbol tests pass.
- [ ] **Autonomous runtime:** Often missing deterministic recovery — verify replay from event log reproduces same portfolio state.
- [ ] **Risk controls:** Often missing fail-closed semantics — verify kill-switch drill blocks new orders during injected faults.

## Recovery Strategies

When pitfalls occur despite prevention, how to recover.

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| Broker event-semantics drift | MEDIUM | Freeze parity release, capture failing traces, patch mapper/reducer, rerun replay suite before unfreeze |
| Leakage-detected strategy batch | LOW | Invalidate affected experiments, patch feature pipeline, rerun full validation and promotion gates |
| Autonomous state divergence | HIGH | Engage kill-switch, reconcile broker vs internal ledger, replay from last consistent checkpoint, post-incident rule hardening |
| Risk-limit bypass incident | HIGH | Halt trading, enforce hard gate hotfix, run root-cause analysis, require kill-switch drill sign-off before resume |

## Pitfall-to-Phase Mapping

How roadmap phases should address these pitfalls.

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| Broker Event-Semantics Drift | Phase 1 - API Parity Contract + Replay Harness | Replay captured broker traces in CI with zero semantic diffs |
| Time/Session Calendar Mismatch | Phase 1 - Market Calendar & Time Semantics | Boundary tests across pre-open/open/close + holiday regression suite |
| Unrealistic Fill/Microstructure Model | Phase 2 - Execution Simulator Fidelity + Calibration | Calibration error within agreed tolerance vs observed paper/live references |
| Look-Ahead Leakage in Strategy Features | Phase 3 - Data Pipeline Integrity & Leakage Testing | Automated leakage tests must pass for every promoted strategy |
| Survivorship/Corporate-Action Contamination | Phase 3 - Historical Data Correctness & Universe Construction | Corporate-action event tests + delisted-universe backtest parity checks |
| Strategy-Lab Multiple-Testing Overfit | Phase 4 - Strategy Lab Governance & Statistical Validation | Walk-forward consistency and overfit diagnostics meet promotion thresholds |
| Non-Deterministic Autonomous Execution State | Phase 5 - Autonomous Runtime Reliability & Reconciliation | Deterministic replay + daily reconciliation SLO met |
| Risk Controls as Soft Policies | Phase 5 - Risk Engine Hardening & Operational Controls | Chaos/fault drills prove fail-closed behavior and kill-switch response |

## Sources

- Kite Connect API docs: Orders, WebSocket, Postbacks, User/Auth
  - https://kite.trade/docs/connect/v3/orders/
  - https://kite.trade/docs/connect/v3/websocket/
  - https://kite.trade/docs/connect/v3/postbacks/
  - https://kite.trade/docs/connect/v3/user/
- NSE market timing references (cash market sessions and updates)
  - https://www.nseindia.com/static/market-data/market-timings
  - https://www.nseindia.com/products-services/equity-market-pre-open
- SEBI circular on retail algorithmic trading safeguards
  - https://www.sebi.gov.in/legal/circulars/feb-2025/safer-participation-of-retail-investors-in-algorithmic-trading_91614.html
- Data-snooping / overfitting references
  - Lo, A. W., & MacKinlay, A. C. (1989/1990): https://www.nber.org/papers/w3001
  - Bailey et al., "The Probability of Backtest Overfitting": https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253
- Practical leakage detection pattern in trading backtests
  - https://www.freqtrade.io/en/stable/lookahead-analysis/

---
*Pitfalls research for: Kite-compatible paper-trading parity and autonomous strategy/backtest pipeline*
*Researched: 2026-03-03*
