# Feature Research

**Domain:** Realistic paper-trading + autonomous swing-trading platform (Indian cash equities, Kite-compatible)
**Researched:** 2026-03-03
**Confidence:** MEDIUM

## Feature Landscape

### Table Stakes (Users Expect These)

Features users assume exist. Missing these = product feels incomplete.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Kite-compatible order/account/portfolio REST APIs | Existing algo users expect near drop-in compatibility with established broker API shape | HIGH | Must cover place/modify/cancel, order history, trades, positions, holdings, margins, funds, and realistic error semantics. |
| Real-time market + order update streaming | Automation depends on low-latency state updates, not only polling | HIGH | WebSocket with reconnect/resync, heartbeat, and sequence-safe processing. |
| Complete order lifecycle simulation | Users expect realistic statuses, partial fills, rejects, cancellations, and modifications | HIGH | Include interim states, final states, and post-trade reconciliation semantics. |
| Realistic fill model (marketability + partial fills + slippage hooks) | Paper trading without realistic fills creates false confidence | HIGH | At minimum: marketable-fill rules, configurable spread/slippage, random partial-fill behavior, and latency model. |
| Market-session + exchange constraints | Orders must obey exchange timings, holidays, AMO/session behavior | MEDIUM | Enforce calendar windows, AMO rules, and symbol tradability constraints by session. |
| Risk and buying-power checks | Autonomous systems must fail safe by default | HIGH | Pre-trade checks (quantity/notional/leverage), runtime limits, and margin/buying power restrictions. |
| Historical + intraday data access for research/backtests | Strategy iteration requires consistent historical + live-like data paths | MEDIUM | OHLCV/candles, instrument master, quote snapshots, and data quality/versioning policy. |
| Strategy execution scheduler for 2-15 day swing horizon | Core user outcome is automated swing execution, not only APIs | MEDIUM | Daily/interval signal evaluation, order generation, and idempotent execution windows. |
| Observability + audit trail | Users must debug and trust autonomous decisions | MEDIUM | Persist decision logs, order intents, model inputs, risk-check results, and execution outcomes. |
| Authentication/session realism | Users expect production-like token/session expiry behavior | MEDIUM | Access token lifecycle, refresh semantics, and failure behavior parity. |

### Differentiators (Competitive Advantage)

Features that set the product apart. Not required, but valuable.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Near byte-level Kite behavioral parity (including edge-case errors) | Minimizes migration risk for external users and improves trust in simulation results | HIGH | Match payload structure, status transitions, error codes, and websocket nuances as closely as practical. |
| Microstructure-aware paper execution engine | Produces materially more believable paper PnL and drawdown behavior | HIGH | Depth-aware queue approximation, latency buckets, freeze-limit slicing behavior, and session edge cases. |
| Strategy Lab agent (template mutation + rule synthesis) | Accelerates strategy discovery beyond manual scripting | HIGH | Candidate generation, constrained search space, and reproducible experiment tracking. |
| Promotion gate from research to autonomous runtime | Reduces overfit strategies reaching autonomous execution | MEDIUM | Require out-of-sample criteria (win-rate/profit-factor/drawdown/max consecutive losses) before promotion. |
| Champion-challenger + shadow mode for autonomous trader | Enables safe iterative improvement without disrupting current strategy | MEDIUM | Run proposed strategy in paper shadow alongside active strategy, compare drift and stability before swap. |
| Explainable decision artifacts per trade | Increases user trust and debugging speed | MEDIUM | Store signal stack, threshold decisions, risk checks, and reason codes for each order. |
| Broker abstraction layer for future live routing | Preserves v1 paper safety while reducing rework for v2 live trading | MEDIUM | Keep execution adapter boundaries strict: order intent -> broker adapter -> normalized events. |

### Anti-Features (Commonly Requested, Often Problematic)

Features that seem good but create problems.

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|-----------------|-------------|
| "Auto-go-live" (one-click promote paper strategy directly to real money) | Fast path to monetization and excitement | High safety/compliance risk; encourages under-validated strategies | Keep paper-only in v1 and require explicit human approval + staged rollout in v2 |
| v1 multi-asset sprawl (F&O, crypto, global equities together) | Appears to broaden TAM quickly | Explodes market-rule complexity and delays core parity quality | Keep v1 focused on NSE/BSE cash equities; add assets after parity + reliability metrics are met |
| Fully self-optimizing black-box agent retraining continuously | Sounds "AI-native" and hands-off | High overfitting/drift risk; poor auditability | Controlled retraining windows + locked evaluation datasets + promotion gates |
| Tick-perfect simulator promise | Appeals to precision-minded users | Not feasible without full venue microstructure visibility; false claims hurt trust | Publish transparent "fidelity tiers" and known simulation limitations |
| UI-heavy discretionary tooling in v1 | Broadens apparent usefulness | Distracts from API realism and autonomous core loop | Prioritize API + execution realism + strategy lifecycle first |

## Feature Dependencies

```
[Autonomous Swing Scheduler]
    └──requires──> [Order Lifecycle + Execution Simulator]
                       └──requires──> [Market Data + Session Calendar]

[Promotion Gate]
    └──requires──> [Backtesting + Walk-forward Evaluation]
                       └──requires──> [Historical Data Quality + Corporate Actions Policy]

[Near Kite Parity]
    └──requires──> [API Surface Compatibility]
                       └──requires──> [Auth/Token/Rate-limit/Error Semantics]

[Explainable Decision Artifacts] ──enhances──> [Autonomous Swing Scheduler]
[Champion-Challenger Shadow Mode] ──enhances──> [Promotion Gate]

[Auto-Go-Live] ──conflicts──> [Paper-only v1 Safety Constraint]
[Multi-asset v1 Scope] ──conflicts──> [NSE/BSE Cash-Equity Focus]
```

### Dependency Notes

- **Autonomous Swing Scheduler requires Order Lifecycle + Execution Simulator:** Strategy signals are only meaningful if execution outcomes (fills, rejects, delays) are realistically modeled.
- **Order Lifecycle + Execution Simulator requires Market Data + Session Calendar:** Fill probability and order validity depend on quotes, depth proxies, and exchange session state.
- **Promotion Gate requires Backtesting + Walk-forward Evaluation:** Promotion quality needs repeatable, out-of-sample metrics rather than single-period backtests.
- **Backtesting + Walk-forward Evaluation requires Historical Data Quality + Corporate Actions Policy:** Strategy metrics are invalid if splits/dividends/adjustments are inconsistent.
- **Near Kite Parity requires API Surface Compatibility:** External user adoption depends on low-friction migration of existing bots.
- **API Surface Compatibility requires Auth/Token/Rate-limit/Error Semantics:** Behavioral mismatch in failures is often more damaging than success-path mismatch.
- **Explainable Decision Artifacts enhances Autonomous Swing Scheduler:** Improves debugging, trust, and post-mortems for bad runs.
- **Champion-Challenger Shadow Mode enhances Promotion Gate:** Enables safety checks in live-like paper conditions before switching active strategy.
- **Auto-Go-Live conflicts with Paper-only v1 Safety Constraint:** Undermines v1 safety and validation-first positioning.
- **Multi-asset v1 Scope conflicts with NSE/BSE Cash-Equity Focus:** Broad scope slows parity and increases defect surface.

## MVP Definition

### Launch With (v1)

Minimum viable product — what's needed to validate the concept.

- [ ] Kite-compatible core APIs + websocket order/market streams — essential for migration-friendly developer adoption
- [ ] Realistic paper execution engine (partial fills, slippage, latency/session constraints, rejects) — essential for trustable simulation
- [ ] Autonomous swing execution loop (2-15 day horizon) with hard risk controls — essential to prove autonomous value
- [ ] Historical data + backtest baseline + buy-and-hold comparator — essential for strategy qualification
- [ ] Promotion gate (minimum win-rate/profit-factor/drawdown thresholds) — essential to prevent weak strategies entering runtime
- [ ] Audit logs and decision traces — essential for debugging and trust

### Add After Validation (v1.x)

Features to add once core is working.

- [ ] Strategy Lab agent (hybrid template mutation + rule synthesis) — add once baseline autonomous loop stability is proven
- [ ] Champion-challenger shadow deployment workflow — add once multiple viable strategies exist
- [ ] Advanced risk overlays (volatility scaling, correlation caps, sector exposure controls) — add once base risk controls are stable
- [ ] Rich observability dashboards and alerting workflows — add once core logs/events are reliable

### Future Consideration (v2+)

Features to defer until product-market fit is established.

- [ ] Live-money routing via broker adapters — defer until paper parity and safety SLOs are consistently met
- [ ] Derivatives and multi-market expansion — defer until cash-equity engine is robust and extensible
- [ ] Institutional execution algos (TWAP/VWAP/venue routing) — defer until clear user demand and infra maturity
- [ ] LLM-driven narrative/news reasoning in production execution path — defer until evaluation framework proves robust edge

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Kite-compatible API + websocket parity | HIGH | HIGH | P1 |
| Realistic execution simulator (fills/slippage/latency/session) | HIGH | HIGH | P1 |
| Autonomous swing runtime + risk guardrails | HIGH | HIGH | P1 |
| Backtesting + promotion gate | HIGH | MEDIUM | P1 |
| Auditability and explainable trade decisions | HIGH | MEDIUM | P1 |
| Strategy Lab agent | MEDIUM | HIGH | P2 |
| Champion-challenger shadow mode | MEDIUM | MEDIUM | P2 |
| Advanced portfolio-level risk overlays | MEDIUM | MEDIUM | P2 |
| Live broker routing adapters | HIGH | HIGH | P3 |
| Multi-asset expansion (F&O/global/crypto) | MEDIUM | HIGH | P3 |

**Priority key:**
- P1: Must have for launch
- P2: Should have, add when possible
- P3: Nice to have, future consideration

## Competitor Feature Analysis

| Feature | Competitor A | Competitor B | Our Approach |
|---------|--------------|--------------|--------------|
| API-first trading surface | Kite Connect: established REST + websocket ecosystem focused on Indian markets | Alpaca: API-first platform with separate paper/live endpoints and streaming updates | Keep Kite-compatible surface as primary contract for Indian-equity users |
| Paper-trading realism | IBKR: paper sim with documented limitations and delayed-data caveats if unsubscribed | Alpaca: real-time paper simulation with explicit assumptions/limits (e.g., random partial fills) | Publish explicit simulator assumptions and target higher realism for Indian swing context |
| Strategy research-to-deployment workflow | QuantConnect: integrated research/backtest/live pipeline, but default paper model has simplified fills/slippage | Alpaca/Kite: APIs strong, strategy lifecycle tooling mostly external | Build native promotion-gated pipeline from strategy lab/backtest to autonomous paper execution |
| Risk protections | Alpaca: PDT/DTMC and order sanity protections (also reflected in paper) | Kite: RMS-related statuses and order protection controls in API | Add strict autonomous-specific kill-switches and per-trade/day/portfolio hard limits beyond broker-like checks |

## Sources

- Zerodha Kite Connect API product page: https://zerodha.com/products/api/
- Kite Connect orders docs: https://kite.trade/docs/connect/v3/orders/
- Kite Connect websocket docs: https://kite.trade/docs/connect/v3//websocket/
- Kite Connect market quotes docs: https://kite.trade/docs/connect/v3/market-quotes/
- Kite Connect historical data docs: https://kite.trade/docs/connect/v3/historical/
- QuantConnect paper trading docs: https://www.quantconnect.com/docs/v2/cloud-platform/live-trading/brokerages/quantconnect-paper-trading
- IBKR paper trading glossary/limitations: https://www.interactivebrokers.com/campus/glossary-terms/paper-trading-account/
- IBKR paper delayed-data note: https://www.interactivebrokers.com/en/trading/papertrader-delayed-data.php
- Alpaca paper trading docs: https://docs.alpaca.markets/docs/trading/paper-trading/
- Alpaca websocket streaming docs: https://docs.alpaca.markets/v1.3/docs/websocket-streaming
- Alpaca user protection docs: https://docs.alpaca.markets/v1.3/docs/user-protection

---
*Feature research for: realistic paper-trading + autonomous swing-trading platforms*
*Researched: 2026-03-03*
