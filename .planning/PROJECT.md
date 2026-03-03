# Autonomous Trader Investor

## What This Is

Autonomous Trader Investor is a swing-trading platform for Indian equities that starts with a high-fidelity paper trading layer exposing Kite-compatible APIs and then runs fully autonomous strategy research and paper execution on top. It is built for external users who need a realistic, developer-friendly environment to iterate safely before live deployment. The system combines technical, news, and fundamental inputs, with v1 prioritizing technical and price-driven decisioning.

## Core Value

Deliver a highly realistic, Kite-compatible paper trading and autonomous experimentation platform where users can trust simulated execution behavior before risking real capital.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Build near byte-level, high-behavioral-parity Kite-compatible paper trading APIs (including high-parity websocket and error semantics) for Indian equities.
- [ ] Provide realistic paper order simulation with slippage, partial fills, queue/latency behavior, market-hours constraints, and real session/token expiry semantics.
- [ ] Ship an autonomous swing trading system (2-15 day horizon) using technical and price signals first, with architecture ready to incorporate news and fundamentals.
- [ ] Build a strategy lab agent that generates candidate strategies via hybrid template mutation and rule synthesis, backtests them, and compares outcomes to buy-and-hold.
- [ ] Enforce gated promotion from strategy lab to autonomous trader using win-rate-led evaluation plus hard risk thresholds (including max drawdown and profit-factor floors).
- [ ] Enforce strict autonomous risk controls (hard per-trade/day/portfolio limits, stop-loss policy, and drawdown kill-switch behavior).
- [ ] Deliver a live-capable architecture via explicit broker abstraction plug points while keeping v1 execution paper-only.

### Out of Scope

- Live-money order routing in v1 runtime — initial release must prioritize safe simulation and parity validation.
- Partial Kite endpoint support — parity contract requires no endpoint gaps for targeted scope in v1.
- Derivatives (F&O) and multi-market support in v1 — initial focus is Indian cash equities swing trading.

## Context

The project addresses a developer parity gap: there is no sufficiently realistic Kite-compatible sandbox that allows safe algo iteration with trustworthy execution behavior. The user also identified strategy performance and workflow fragmentation as important concerns, so the platform unifies API simulation, strategy generation, backtesting, and autonomous paper execution in one system. v1 success is reliability of simulation and execution realism rather than immediate return maximization.

For strategy research and deployment, the platform should support continuous experimentation loops: generate strategies, run historical tests, compare against buy-and-hold, and only promote qualified strategies with guardrails. The product is intended for external users, so compatibility, predictability, and trust are core adoption drivers.

## Constraints

- **Market Scope**: Indian equities (NSE/BSE cash) only for v1 — keeps domain complexity manageable while validating core value.
- **API Compatibility**: Behavioral parity with near byte-level alignment for Kite-compatible APIs — minimizes migration friction for existing tooling.
- **Execution Realism**: Realistic microstructure simulation (slippage, partial fills, latency, market constraints) — simulation trust is the primary success metric.
- **Risk Governance**: Hard autonomous risk limits and kill-switches are mandatory — prevents unsafe or unstable autonomous behavior.
- **Architecture**: Live-capable via explicit broker abstraction while keeping v1 paper-only — enables future live transition without compromising initial safety.
- **Rate Limiting**: Relaxed API limits in v1 paper mode — supports rapid developer experimentation while maintaining compatibility orientation.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Focus v1 on Indian cash equities swing trading (2-15 days) | Establish clear scope and realistic first deployment target | — Pending |
| Start with full/near-byte-level Kite-compatible paper API parity including websocket and errors | External users need migration-friendly compatibility and reliable simulation contracts | — Pending |
| Keep v1 paper-only but enforce live-capable architecture | Preserve safety now while reducing rework for future live routing | — Pending |
| Prioritize technical + price signals in v1 decisioning | Deliver reliable core decision loop before broad multi-signal expansion | — Pending |
| Use hybrid strategy generation (template mutation + rule synthesis) | Combine proven templates with exploratory discovery | — Pending |
| Require gated strategy promotion vs buy-and-hold with risk thresholds | Avoid deploying fragile or overfit strategies into autonomous execution | — Pending |

---
*Last updated: 2026-03-03 after initialization*
