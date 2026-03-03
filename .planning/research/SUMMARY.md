# Project Research Summary

**Project:** Autonomous Trader Investor
**Domain:** Kite-compatible paper brokerage and autonomous swing-trading platform for Indian cash equities
**Researched:** 2026-03-03
**Confidence:** MEDIUM-HIGH

## Executive Summary

This project is an API-first trading infrastructure product: a high-fidelity paper broker that mirrors Kite behavior and powers an autonomous swing-trading lifecycle on top. The combined research is consistent that experts build this in layers: compatibility contracts first, then deterministic execution/ledger/risk core, then research and promotion workflows, and only later advanced strategy intelligence. The most important practical decision is to optimize for behavioral correctness and auditability before optimization or breadth.

The recommended approach is a modular monolith with strict domain boundaries (`orders`, `execution`, `portfolio`, `risk`, `strategy`, `promotion`) and a hard broker-adapter boundary so v1 remains paper-only while staying live-capable. Use Python/FastAPI/PostgreSQL as the core, add TimescaleDB and Redis for time-series and low-latency paths, and run long-lived autonomous workflows through Temporal with event-driven seams via NATS. Feature scope should stay narrow for launch: NSE/BSE cash only, realistic execution simulation, autonomous 2-15 day swing loop, promotion gates, and full decision/audit traces.

The dominant risks are semantic drift from Kite behavior, unrealistic fills, time/session mistakes, and data leakage/overfitting in strategy lab outputs. Mitigation is clear from research: parity replay harnesses, exchange-calendar enforcement, calibrated microstructure simulation, point-in-time data discipline, non-bypassable hard risk gates, and deterministic reconciliation by event log replay.

## Key Findings

### Recommended Stack

The stack research supports a pragmatic, production-ready path with strong source quality for core components and versions. Python 3.14.3 + FastAPI 0.135.1 provides rapid parity-heavy API iteration; PostgreSQL 18.3 is the required system of record for orders/positions/audit; and Next.js 16.1.6 supports the strategy and operations surfaces. The architecture should remain event-aware (NATS JetStream) and workflow-durable (Temporal 1.30.1) to safely run autonomous loops.

TimescaleDB 2.25.1 and Redis 7.4.x are recommended but should be treated as optimization enablers rather than blockers for first delivery. The stack guidance is opinionated against Mongo primary ledgers, Celery-only workflow state machines, and premature microservice/Kubernetes expansion.

**Core technologies:**
- Python 3.14.3: backend/runtime for API, simulator, and strategy orchestration — strongest ecosystem fit for quant/trading and async IO.
- FastAPI 0.135.1: Kite-compatible REST and websocket control plane — fast delivery and strong typed contract ergonomics.
- PostgreSQL 18.3: transactional source of truth for ledger and audit trails — mandatory ACID behavior for broker-like correctness.
- NATS JetStream 2.12.4: internal event bus for lifecycle and market events — low operational overhead with durable stream options.
- Temporal 1.30.1: durable autonomous workflows and gating — safer retries/state handling for long-running execution flows.
- Next.js 16.1.6: strategy lab and ops UI — mature TS/React stack for operator tooling.

### Expected Features

The feature research converges on five launch-critical outcomes: compatibility, execution realism, autonomous swing operation, promotion governance, and auditability. Differentiators should be added only after baseline runtime reliability and simulation trust are proven.

**Must have (table stakes):**
- Kite-compatible order/account/portfolio APIs with websocket updates — required for external user adoption and migration.
- Realistic order lifecycle simulation (partial fills, rejects, slippage, latency, session constraints) — required for trustworthy paper outcomes.
- Autonomous swing scheduler (2-15 days) with hard risk limits and kill-switches — required to prove autonomous value safely.
- Historical/intraday data + backtesting baseline + promotion gate — required to prevent weak strategies entering runtime.
- Decision and audit traces — required for debugging and trust.

**Should have (competitive):**
- Near byte-level behavioral parity, including failure semantics.
- Champion-challenger shadow mode.
- Explainable per-trade decision artifacts.
- Strategy lab candidate generation/mutation automation.

**Defer (v2+):**
- Live-money routing.
- Multi-asset expansion (F&O/global/crypto).
- Continuous black-box auto-retraining and auto-go-live flows.

### Architecture Approach

The architecture recommendation is a compatibility facade over a safety-first domain core, backed by immutable event history and materialized read models. Key patterns are hexagonal design with broker ports, event-sourced order lifecycle with deterministic reducers, and a strict gate pipeline (`Generate -> Backtest -> Promote -> Execute`). Build order should start with contracts and deterministic OMS/ledger, then enforce non-bypassable risk, then expose facades, then add strategy/promotion/autonomous workflows.

**Major components:**
1. Kite REST/WS/Auth compatibility layer — maintains payload and behavioral parity with contract tests.
2. Sim OMS + Execution + Portfolio/Ledger core — controls order states, fills, and cash/position truth.
3. Risk engine and kill-switch boundary — enforces hard pre-trade and runtime constraints.
4. Strategy lab + backtesting + promotion gate — governs candidate quality and release eligibility.
5. Autonomous executor workflows — runs approved strategies with idempotency and reconciliation.

### Critical Pitfalls

1. **Broker semantic drift from Kite** — prevent via recorded-trace replay tests in CI (not schema-only parity).
2. **Time/session calendar mismatch** — prevent with explicit NSE/BSE calendar service and boundary testing.
3. **Unrealistic fill model** — prevent with calibrated slippage/latency/partial-fill/no-fill modeling.
4. **Look-ahead leakage and survivorship bias** — prevent with point-in-time datasets, leakage tests, and corporate-action-aware universes.
5. **Soft risk controls and nondeterministic runtime state** — prevent with mandatory hard-gate risk checks, idempotent commands, append-only events, and reconciliation loops.

## Implications for Roadmap

Based on research, suggested phase structure:

### Phase 1: Parity Contracts, Time Semantics, and Core Ledger
**Rationale:** All downstream work depends on correct API behavior, deterministic order state, and exchange-time correctness.
**Delivers:** Kite contract fixtures/replay harness, session/calendar service, deterministic Sim OMS + portfolio ledger baseline.
**Addresses:** Kite-compatible API + websocket expectations, order lifecycle foundation.
**Avoids:** Broker semantic drift; session/calendar mismatch.

### Phase 2: Execution Fidelity and Hard Risk Controls
**Rationale:** Autonomous and backtest claims are invalid without realistic fills and non-bypassable risk.
**Delivers:** Slippage/latency/partial-fill model with calibration loop, centralized hard pre-trade risk gate, kill-switch drills.
**Uses:** PostgreSQL event history, Redis/NATS low-latency state/event flow.
**Implements:** Execution and risk bounded contexts.
**Avoids:** Optimistic paper PnL and soft-policy risk bypasses.

### Phase 3: Data Integrity and Promotion-Grade Backtesting
**Rationale:** Strategy qualification must be statistically and data-lineage correct before automation scale-up.
**Delivers:** Point-in-time data pipeline, corporate-action and universe correctness, leakage/survivorship test suite, baseline promotion gate metrics.
**Addresses:** Historical + intraday research path and gate criteria.
**Avoids:** Look-ahead leakage and survivorship contamination.

### Phase 4: Strategy Lab Governance and Controlled Autonomy
**Rationale:** Candidate generation is useful only with anti-overfit governance and controlled rollout mechanics.
**Delivers:** Strategy lab mutation/synthesis workflows, walk-forward validation, champion-challenger shadow mode, explainable decision artifacts.
**Addresses:** Differentiator features with safety constraints.
**Avoids:** Multiple-testing overfit and opaque strategy promotion.

### Phase 5: Runtime Reliability, Observability, and Live-Ready Boundary
**Rationale:** Before any broader adoption, autonomous runtime must be recoverable, inspectable, and operationally stable.
**Delivers:** Deterministic replay/reconciliation SLOs, full audit/telemetry, chaos/fault drills, disabled-but-complete live broker adapter boundary.
**Addresses:** Trust and operations requirements for external users.
**Avoids:** State divergence incidents and unrecoverable production failures.

### Phase Ordering Rationale

- Dependencies require parity/time/order-state correctness before strategy intelligence.
- Architectural boundaries naturally group into core trading safety first, research/promotion second, and operational hardening third.
- Pitfall mapping strongly aligns to this order: Phase 1-2 remove correctness hazards; Phase 3-4 remove statistical hazards; Phase 5 removes operational hazards.

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 2:** Microstructure calibration methodology for Indian equities and acceptable fidelity metrics.
- **Phase 3:** Point-in-time data sourcing and corporate-action normalization policy specifics.
- **Phase 4:** Statistical controls for strategy search (multiple-testing and robustness thresholds).

Phases with standard patterns (skip research-phase):
- **Phase 1:** Kite contract testing, event-driven OMS baseline, and exchange-calendar enforcement are well documented.
- **Phase 5:** Observability stack and reconciliation mechanics are standard once architecture contracts are fixed.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Versions and core components were validated mostly from official release/docs channels; only some infra choices are contextual trade-offs. |
| Features | MEDIUM | Strong domain fit, but differentiator prioritization remains product-strategy dependent and should be validated with early users. |
| Architecture | MEDIUM | Patterns are robust and aligned with domain, but throughput and boundary split decisions need empirical load data. |
| Pitfalls | HIGH | Risks are concrete, domain-specific, and map directly to prevention and verification strategies. |

**Overall confidence:** MEDIUM-HIGH

### Gaps to Address

- **Parity target granularity:** Define exact endpoint and websocket packet coverage for v1 Kite parity contract.
- **Calibration baseline:** Obtain representative reference datasets to tune slippage/latency/partial-fill realism.
- **Data governance:** Lock point-in-time vendor policy, corporate-action handling, and delisted-symbol universe history.
- **Promotion thresholds:** Finalize objective pass/fail gates (drawdown/profit factor/stability) by market regime.
- **Operational SLOs:** Define reconciliation, kill-switch response, and replay recovery objectives before broader rollout.

## Sources

### Primary (HIGH confidence)
- https://kite.trade/docs/connect/v3/orders/ — order APIs and lifecycle semantics.
- https://kite.trade/docs/connect/v3/websocket/ — websocket protocol expectations.
- https://kite.trade/docs/connect/v3/postbacks/ — async update semantics.
- https://kite.trade/docs/connect/v3/changelog/ — contract drift tracking.
- https://www.python.org/downloads/ — runtime version validation.
- https://www.postgresql.org/docs/current/release.html — database version validation.
- https://pypi.org/ and https://registry.npmjs.org/ package endpoints — framework/library version validation.

### Secondary (MEDIUM confidence)
- https://docs.alpaca.markets/docs/trading/paper-trading/ — paper-trading behavior patterns and safeguards.
- https://www.interactivebrokers.com/campus/glossary-terms/paper-trading-account/ — simulator limitations reference.
- https://www.quantconnect.com/docs/v2/cloud-platform/live-trading/brokerages/quantconnect-paper-trading — research-to-paper workflow comparison.
- https://vectorbt.dev/getting-started/features/ and https://www.backtrader.com/docu/ — backtesting/simulation implementation references.

### Tertiary (LOW confidence)
- None identified; no single-source speculative recommendation was kept as a roadmap-critical dependency.

---
*Research completed: 2026-03-03*
*Ready for roadmap: yes*
