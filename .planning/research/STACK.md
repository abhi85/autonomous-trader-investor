# Stack Research

**Domain:** Kite-compatible paper trading API + autonomous swing-trading research/execution platform (Indian equities)
**Researched:** 2026-03-03
**Confidence:** HIGH

## Recommended Stack

### Core Technologies

| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| Python | 3.14.3 | Main backend/runtime for API, simulator, strategy lab, risk engine | Standard quant/trading ecosystem, best library support, and first-class async for websocket + execution orchestration. **Confidence: HIGH** |
| FastAPI | 0.135.1 | Kite-compatible HTTP API + websocket control endpoints | Mature ASGI stack, high throughput, Pydantic v2 alignment, fast iteration for parity-heavy API surfaces. **Confidence: HIGH** |
| PostgreSQL | 18.3 | Source-of-truth ledger (orders, executions, positions, audit/risk events) | ACID guarantees and relational consistency are mandatory for broker-like behavior and reproducible simulation outcomes. **Confidence: HIGH** |
| TimescaleDB | 2.25.1 | Time-series acceleration for candles/ticks/features/backtest metrics | Keeps one SQL system for both transactional + time-series workloads; simplifies operations vs separate TSDB early on. **Confidence: MEDIUM** |
| Redis | 7.4.x | Low-latency cache/session state/rate-limit buckets/pubsub fanout | Standard for transient market/session state and high-frequency read paths around parity/websocket semantics. **Confidence: MEDIUM** |
| NATS Server (JetStream) | 2.12.4 | Internal event bus (market data, order lifecycle, risk/control events) | Lean operational footprint, predictable latency, durable streams when needed, simpler than Kafka at this scale. **Confidence: HIGH** |
| Temporal Server | 1.30.1 | Durable workflow engine for autonomous strategy runs and gated promotions | Strong fit for long-running/retryable stateful workflows where correctness beats raw queue throughput. **Confidence: HIGH** |
| Next.js | 16.1.6 | Strategy lab UI, experiment dashboard, controls/ops surfaces | Standard React full-stack framework with strong TS integration and production-ready frontend tooling. **Confidence: HIGH** |

### Supporting Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pydantic | 2.12.5 | Strict schema validation and typed contracts | Use for all API payloads and websocket message contracts to maintain Kite-compatible semantics. |
| SQLAlchemy | 2.0.48 | ORM + SQL core for transactional domain model | Use for write paths and complex relational queries with explicit migrations. |
| Alembic | 1.18.4 | DB schema migrations | Use for deterministic schema evolution and CI migration checks. |
| psycopg | 3.3.3 | PostgreSQL sync/async driver | Default DB driver for app and worker services. |
| redis-py (`redis`) | 7.2.1 | Redis client for Python services | Use for caching, ephemeral state, and pubsub-backed fanout helpers. |
| websockets | 16.0 | High-throughput websocket server/client primitives | Use where raw websocket flows need tighter control than framework defaults. |
| httpx | 0.28.1 | Async HTTP client | Use for broker abstraction adapters and external data/news/fundamental connectors. |
| polars | 1.38.1 | Fast dataframe engine for feature engineering/backtests | Prefer for large historical datasets and vectorized lab workloads. |
| backtesting | 0.6.5 | Lightweight strategy backtesting framework | Use for quick candidate screening before heavier custom simulation passes. |
| scikit-learn | 1.8.0 | Baseline ML toolkit for signal experimentation | Use for interpretable baseline models and feature pipelines before deep models. |
| opentelemetry-sdk | 1.39.1 | Traces/metrics/log correlation | Use across API/simulator/workflow services for end-to-end observability. |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| uv (Astral) | Python env + package management | Pin lockfiles and use isolated per-service environments in monorepo. |
| ruff | Linting + formatting | Replace fragmented flake8/isort stacks with one fast toolchain. |
| mypy | Static type checks | Enforce at service boundaries (API contracts, risk rules, broker adapters). |
| pytest | Tests (unit/integration/parity) | Add parity fixtures for Kite error semantics and websocket behavior replay. |
| Prometheus + Grafana + Loki | Metrics, dashboards, logs | Minimum production observability baseline for autonomous execution systems. |

## Installation

```bash
# Python runtime + dependency manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Backend core
uv add fastapi==0.135.1 uvicorn==0.41.0 pydantic==2.12.5 sqlalchemy==2.0.48 alembic==1.18.4 psycopg==3.3.3 redis==7.2.1 websockets==16.0 httpx==0.28.1

# Strategy lab + research
uv add polars==1.38.1 pandas==3.0.1 backtesting==0.6.5 scikit-learn==1.8.0 lightgbm==4.6.0

# Observability
uv add opentelemetry-sdk==1.39.1 structlog==25.5.0

# Dev dependencies
uv add --dev pytest==9.0.2 ruff==0.15.4 mypy==1.19.1

# Frontend strategy lab
npm install next@16.1.6 react@19.2.4 typescript@5.9.3 @tanstack/react-query@5.90.21
```

## Alternatives Considered

| Recommended | Alternative | When to Use Alternative |
|-------------|-------------|-------------------------|
| NATS JetStream | Apache Kafka/Redpanda | Choose Kafka/Redpanda when event retention/replay at very high throughput (multi-TB/day) is a day-1 requirement. |
| FastAPI | Go (Gin/Fiber/Connect) | Choose Go when ultra-low latency under very high concurrent websocket fanout is the dominant constraint and team has Go depth. |
| PostgreSQL + TimescaleDB | ClickHouse + Postgres split | Choose split-storage once analytical volume/query concurrency starts impacting transactional latency envelopes. |
| Temporal | Celery + Redis/RabbitMQ | Choose Celery only for simpler stateless async jobs; avoid it for durable long-running strategy/risk workflows. |
| Backtesting + custom simulator | vectorbt-first architecture | Choose vectorbt-first only if most research is vectorized/offline and event-driven execution realism is secondary. |

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| MongoDB as primary order/execution ledger | Weak fit for strict transactional invariants, reconciliation, and broker-style auditability | PostgreSQL 18.3 (plus TimescaleDB extension where needed) |
| Celery-only orchestration for autonomous execution state machines | Retries and distributed state are hard to reason about for kill-switch/gating semantics | Temporal workflows + explicit domain state in Postgres |
| Backtrader as primary research core | Legacy ergonomics/perf limitations for modern large-scale research loops | Polars + lightweight backtesting + custom event simulator |
| Premature microservices for every domain from day 1 | Excess operational complexity before parity and simulation correctness are validated | Modular monolith + event seams; split services after load/ownership pressure |
| Early Kubernetes-only deployment mandate | Slows iteration in greenfield parity phase | Start with Docker Compose/dev containers; move to k8s after behavior stabilizes |

## Stack Patterns by Variant

**If v1 scope is strictly single-account paper trading (fastest path):**
- Use modular monolith (FastAPI + Postgres + Redis + NATS)
- Because it optimizes delivery speed while keeping clean boundaries for future extraction

**If you need multi-tenant external users + strict audit/replay from day 1:**
- Use service split early: `api-gateway`, `execution-sim`, `market-data`, `strategy-lab`, `risk-engine`, `workflow-orchestrator`
- Because failure isolation and independently scalable hot paths become operationally important quickly

**If strategy lab moves toward heavier ML experimentation:**
- Add offline feature store and batch orchestration layer (e.g., object storage + scheduled training workers)
- Because online execution services should stay deterministic and isolated from experimental compute load

## Version Compatibility

| Package A | Compatible With | Notes |
|-----------|-----------------|-------|
| fastapi@0.135.1 | pydantic@2.12.5 | FastAPI now assumes Pydantic v2 contracts in modern releases. |
| sqlalchemy@2.0.48 | alembic@1.18.4 | Current Alembic line supports SQLAlchemy 2.x migration patterns. |
| next@16.1.6 | react@19.2.4 | Current Next major aligns with React 19 generation. |
| websockets@16.0 | python@3.14.x | Current major supports modern Python async runtime. |
| nats-server@2.12.4 | client libs with JetStream support | Validate exact client feature parity (KV/object store/consumer semantics) before locking SDKs. |

## Sources

- https://kite.trade/docs/connect/v3/ — verified Kite Connect API scope includes REST + WebSocket semantics; parity target baseline. **Confidence: HIGH**
- https://www.python.org/downloads/ — verified current Python download line (3.14.3). **Confidence: HIGH**
- https://www.postgresql.org/docs/current/release.html — verified current Postgres major/minor line (18.3 release notes context). **Confidence: HIGH**
- https://redis.io/downloads/ — verified Redis 7.4 current stable line references and stable tarball guidance. **Confidence: MEDIUM**
- https://pypi.org/pypi/fastapi/json — verified FastAPI 0.135.1. **Confidence: HIGH**
- https://pypi.org/pypi/pydantic/json — verified Pydantic 2.12.5. **Confidence: HIGH**
- https://pypi.org/pypi/sqlalchemy/json — verified SQLAlchemy 2.0.48. **Confidence: HIGH**
- https://pypi.org/pypi/alembic/json — verified Alembic 1.18.4. **Confidence: HIGH**
- https://pypi.org/pypi/psycopg/json — verified psycopg 3.3.3. **Confidence: HIGH**
- https://pypi.org/pypi/redis/json — verified redis-py 7.2.1. **Confidence: HIGH**
- https://pypi.org/pypi/websockets/json — verified websockets 16.0. **Confidence: HIGH**
- https://pypi.org/pypi/httpx/json — verified httpx 0.28.1. **Confidence: HIGH**
- https://pypi.org/pypi/polars/json — verified polars 1.38.1. **Confidence: HIGH**
- https://pypi.org/pypi/backtesting/json — verified backtesting 0.6.5. **Confidence: HIGH**
- https://pypi.org/pypi/scikit-learn/json — verified scikit-learn 1.8.0. **Confidence: HIGH**
- https://pypi.org/pypi/lightgbm/json — verified lightgbm 4.6.0. **Confidence: HIGH**
- https://registry.npmjs.org/next/latest — verified Next.js 16.1.6. **Confidence: HIGH**
- https://registry.npmjs.org/react/latest — verified React 19.2.4. **Confidence: HIGH**
- https://registry.npmjs.org/typescript/latest — verified TypeScript 5.9.3. **Confidence: HIGH**
- https://registry.npmjs.org/@tanstack/react-query/latest — verified TanStack Query 5.90.21. **Confidence: HIGH**
- https://api.github.com/repos/nats-io/nats-server/releases/latest — verified NATS server v2.12.4. **Confidence: HIGH**
- https://api.github.com/repos/temporalio/temporal/releases/latest — verified Temporal v1.30.1. **Confidence: HIGH**
- https://api.github.com/repos/timescale/timescaledb/releases/latest — verified TimescaleDB 2.25.1. **Confidence: HIGH**
- https://api.github.com/repos/astral-sh/uv/releases/latest — verified uv 0.10.7. **Confidence: HIGH**

---
*Stack research for: Kite-compatible paper trading + autonomous swing-trading platform*
*Researched: 2026-03-03*
