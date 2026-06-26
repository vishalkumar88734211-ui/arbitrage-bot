# Troubleshooting and FAQ

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [config.py](file://backend/app/config.py)
- [database.py](file://backend/app/database.py)
- [routes.py](file://backend/app/api/routes.py)
- [engine.py](file://backend/app/bot/engine.py)
- [state.py](file://backend/app/bot/state.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [telegram.py](file://backend/app/notifications/telegram.py)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [docker-compose.yml](file://docker-compose.yml)
- [requirements.txt](file://backend/requirements.txt)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document provides comprehensive troubleshooting guidance for the crypto arbitrage bot. It focuses on diagnosing and resolving common issues such as exchange connectivity problems, API authentication failures, WebSocket connection drops, database errors, bot engine lifecycle issues, strategy execution problems, and frontend communication failures. It also covers performance optimization, memory management, error recovery, configuration validation, dependency resolution, diagnostic commands, log analysis techniques, escalation procedures, and frequently asked questions about bot behavior, exchange limitations, and operational constraints.

## Project Structure
The system consists of:
- Backend service built with FastAPI, exposing REST endpoints and a WebSocket stream, orchestrating the bot engine, and managing database sessions.
- Exchange adapters implementing a unified interface for Delta Exchange and a mock CoinSwitch for development/testing.
- Strategy modules coordinating funding windows, risk management, and trade execution.
- Frontend dashboard using React and a WebSocket hook for live updates.

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>main.py"]
B["API Routes<br/>routes.py"]
C["Bot Engine<br/>engine.py"]
D["Bot State<br/>state.py"]
E["Strategies<br/>arbitrage.py<br/>risk_manager.py<br/>funding_monitor.py"]
F["Exchanges<br/>base.py<br/>delta_exchange.py<br/>coinswitch_mock.py"]
G["Database<br/>database.py"]
H["Notifications<br/>telegram.py"]
end
subgraph "Frontend"
X["React Dashboard"]
Y["useWebSocket Hook<br/>useWebSocket.ts"]
end
X --> |"HTTP/WebSocket"| A
A --> B
B --> C
C --> D
C --> E
E --> F
C --> G
C --> H
```

**Diagram sources**
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [risk_manager.py:1-255](file://backend/app/strategy/risk_manager.py#L1-L255)
- [funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [delta_exchange.py:1-358](file://backend/app/exchanges/delta_exchange.py#L1-L358)
- [coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [telegram.py:1-114](file://backend/app/notifications/telegram.py#L1-L114)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)

**Section sources**
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [risk_manager.py:1-255](file://backend/app/strategy/risk_manager.py#L1-L255)
- [funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [delta_exchange.py:1-358](file://backend/app/exchanges/delta_exchange.py#L1-L358)
- [coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [telegram.py:1-114](file://backend/app/notifications/telegram.py#L1-L114)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)

## Core Components
- Configuration and environment validation: centralized settings with defaults and environment overrides.
- Database initialization and session management: async SQLAlchemy engine and session factory.
- Bot engine lifecycle: start, pause, resume, stop, emergency close, and main loop error handling.
- Strategy orchestration: scanning, entry/exit execution, PnL calculation, and database persistence.
- Exchange abstraction: unified interface for price, balances, orders, positions, and funding data.
- Notifications: Telegram alerts for trade events, errors, and daily summaries.
- Frontend WebSocket: automatic reconnection and message buffering.

**Section sources**
- [config.py:1-45](file://backend/app/config.py#L1-L45)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [engine.py:65-121](file://backend/app/bot/engine.py#L65-L121)
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)

## Architecture Overview
The backend exposes REST endpoints and a WebSocket endpoint. The bot engine periodically scans for arbitrage opportunities, validates trades via risk management and funding monitors, executes simultaneous orders on both exchanges, and streams state updates to subscribed clients.

```mermaid
sequenceDiagram
participant Client as "Dashboard"
participant API as "FastAPI Routes"
participant Engine as "BotEngine"
participant Strat as "ArbitrageStrategy"
participant Risk as "RiskManager"
participant Fund as "FundingMonitor"
participant Ex1 as "DeltaExchange"
participant Ex2 as "CoinSwitchMock"
participant DB as "Database"
Client->>API : "GET /api/ws"
API->>Engine : "subscribe_ws()"
Engine-->>API : "queue"
API-->>Client : "WebSocket accepted"
loop Every 10s
Engine->>Strat : "scan_opportunities()"
Strat->>Risk : "validate_trade(symbol, prices)"
Strat->>Fund : "should_enter(symbol)"
Strat-->>Engine : "opportunities"
Engine->>Strat : "execute_entry(symbol, params)"
Strat->>Ex1 : "place_order(...)"
Strat->>Ex2 : "place_order(...)"
Strat->>DB : "save trade entry"
Engine->>Engine : "_broadcast_state()"
Engine-->>Client : "portfolio/status/running_trade/trades"
end
```

**Diagram sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [engine.py:122-164](file://backend/app/bot/engine.py#L122-L164)
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [arbitrage.py:90-189](file://backend/app/strategy/arbitrage.py#L90-L189)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [funding_monitor.py:125-142](file://backend/app/strategy/funding_monitor.py#L125-L142)
- [delta_exchange.py:267-307](file://backend/app/exchanges/delta_exchange.py#L267-L307)
- [coinswitch_mock.py:147-234](file://backend/app/exchanges/coinswitch_mock.py#L147-L234)
- [database.py:290-307](file://backend/app/database.py#L290-L307)

## Detailed Component Analysis

### Exchange Connectivity and Authentication
Common issues:
- Missing or invalid API keys.
- Network timeouts or HTTP errors from exchange APIs.
- Incorrect base URLs or authentication header mismatches.

Key diagnostics:
- Verify environment variables for exchange credentials and base URLs.
- Test connectivity via exchange adapters’ connect methods.
- Inspect HTTP request logs and error codes.

```mermaid
flowchart TD
Start(["Connectivity Check"]) --> LoadEnv["Load environment settings"]
LoadEnv --> InitAdapter["Initialize exchange adapter"]
InitAdapter --> CallConnect["Call connect()"]
CallConnect --> Ok{"Connected?"}
Ok --> |Yes| Success["Proceed with operations"]
Ok --> |No| AuthErr["Check API key/secret and base URL"]
AuthErr --> Retry["Retry after correcting credentials"]
Retry --> CallConnect
```

**Diagram sources**
- [delta_exchange.py:101-109](file://backend/app/exchanges/delta_exchange.py#L101-L109)
- [coinswitch_mock.py:77-81](file://backend/app/exchanges/coinswitch_mock.py#L77-L81)
- [config.py:12-20](file://backend/app/config.py#L12-L20)

**Section sources**
- [delta_exchange.py:49-109](file://backend/app/exchanges/delta_exchange.py#L49-L109)
- [coinswitch_mock.py:77-81](file://backend/app/exchanges/coinswitch_mock.py#L77-L81)
- [config.py:12-20](file://backend/app/config.py#L12-L20)

### API Authentication Failures
Symptoms:
- HTTP 401/403 responses.
- Signature/header errors.
- Timestamp skew or replay protection failures.

Resolutions:
- Confirm API key and secret correctness.
- Ensure clock synchronization and retry on transient errors.
- Validate Content-Type and signature generation logic.

**Section sources**
- [delta_exchange.py:49-61](file://backend/app/exchanges/delta_exchange.py#L49-L61)
- [delta_exchange.py:94-99](file://backend/app/exchanges/delta_exchange.py#L94-L99)

### WebSocket Connection Drops
Symptoms:
- Frequent disconnects or ping timeouts.
- Messages not updating in the dashboard.

Root causes:
- Network instability or proxy interference.
- Frontend reconnection delays or queue overflow.
- Backend broadcasting errors.

Remediation:
- Enable automatic reconnection in the frontend hook.
- Increase queue capacity and handle timeouts gracefully.
- Monitor keepalive messages and backend broadcast logs.

**Section sources**
- [routes.py:177-222](file://backend/app/api/api/routes.py#L177-L222)
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)

### Database Errors
Symptoms:
- Operational errors during session commit or rollback.
- SQLite file locking or permission issues.

Resolutions:
- Ensure single writer access and proper transaction handling.
- Validate database URL and file permissions.
- Use connection pooling and retries for transient failures.

**Section sources**
- [database.py:36-45](file://backend/app/database.py#L36-L45)
- [arbitrage.py:288-307](file://backend/app/strategy/arbitrage.py#L288-L307)
- [arbitrage.py:308-334](file://backend/app/strategy/arbitrage.py#L308-L334)

### Bot Engine Lifecycle Issues
Symptoms:
- Engine does not start or stops unexpectedly.
- Paused state not respected.
- Graceful shutdown hangs.

Resolutions:
- Verify engine initialization and lifespan management.
- Check state transitions and error backoff logic.
- Ensure cleanup closes exchange clients and tasks.

**Section sources**
- [main.py:28-50](file://backend/app/main.py#L28-L50)
- [engine.py:65-103](file://backend/app/bot/engine.py#L65-L103)
- [engine.py:294-300](file://backend/app/bot/engine.py#L294-L300)

### Strategy Execution Problems
Symptoms:
- No entries despite valid opportunities.
- Partial fills causing imbalances.
- PnL calculations incorrect.

Resolutions:
- Validate risk thresholds and balance checks.
- Handle partial fills by closing positions.
- Review notional matching and leverage constraints.

**Section sources**
- [arbitrage.py:90-189](file://backend/app/strategy/arbitrage.py#L90-L189)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

### Frontend Communication Failures
Symptoms:
- Dashboard not loading data.
- No real-time updates.

Resolutions:
- Confirm WebSocket URL and CORS configuration.
- Validate message parsing and queue sizes.
- Check backend subscription and broadcast logic.

**Section sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [useWebSocket.ts:23-32](file://frontend/src/hooks/useWebSocket.ts#L23-L32)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)

## Dependency Analysis
External dependencies include FastAPI, SQLAlchemy, httpx, websockets, and pydantic-settings. Version compatibility and network access are essential for stable operation.

```mermaid
graph TB
R["requirements.txt"] --> F["FastAPI"]
R --> U["Uvicorn"]
R --> S["SQLAlchemy[asyncio]"]
R --> A["aiosqlite"]
R --> P["Pydantic + Pydantic-Settings"]
R --> H["httpx"]
R --> W["websockets"]
R --> D["python-dotenv"]
```

**Diagram sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

**Section sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

## Performance Considerations
- Optimize exchange polling intervals and reduce redundant API calls.
- Batch database writes and use efficient queries.
- Limit concurrent operations to prevent rate limiting.
- Monitor memory usage and clean up unused queues and caches.
- Use structured logging to identify hotspots and bottlenecks.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

### Exchange Connectivity Issues
- Validate environment variables for exchange credentials and base URLs.
- Test connectivity using adapter connect methods.
- Inspect HTTP errors and timeouts; adjust retry/backoff policies.

**Section sources**
- [delta_exchange.py:101-109](file://backend/app/exchanges/delta_exchange.py#L101-L109)
- [coinswitch_mock.py:77-81](file://backend/app/exchanges/coinswitch_mock.py#L77-L81)
- [config.py:12-20](file://backend/app/config.py#L12-L20)

### API Authentication Failures
- Confirm API key and secret correctness.
- Verify signature generation and timestamp handling.
- Check base URL and Content-Type headers.

**Section sources**
- [delta_exchange.py:49-61](file://backend/app/exchanges/delta_exchange.py#L49-L61)
- [delta_exchange.py:94-99](file://backend/app/exchanges/delta_exchange.py#L94-L99)

### WebSocket Connection Drops
- Enable automatic reconnection in the frontend hook.
- Increase queue capacity and handle timeouts.
- Monitor keepalive and backend broadcast logs.

**Section sources**
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)

### Database Errors
- Ensure proper transaction handling and session lifecycle.
- Validate database URL and file permissions.
- Use retries for transient failures.

**Section sources**
- [database.py:36-45](file://backend/app/database.py#L36-L45)
- [arbitrage.py:288-307](file://backend/app/strategy/arbitrage.py#L288-L307)
- [arbitrage.py:308-334](file://backend/app/strategy/arbitrage.py#L308-L334)

### Bot Engine Lifecycle Issues
- Verify lifespan initialization and shutdown cleanup.
- Check state transitions and error backoff logic.
- Ensure graceful task cancellation and resource closure.

**Section sources**
- [main.py:28-50](file://backend/app/main.py#L28-L50)
- [engine.py:65-103](file://backend/app/bot/engine.py#L65-L103)
- [engine.py:294-300](file://backend/app/bot/engine.py#L294-L300)

### Strategy Execution Problems
- Validate risk thresholds and balance checks.
- Handle partial fills by closing positions.
- Review notional matching and leverage constraints.

**Section sources**
- [arbitrage.py:90-189](file://backend/app/strategy/arbitrage.py#L90-L189)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

### Frontend Communication Failures
- Confirm WebSocket URL and CORS configuration.
- Validate message parsing and queue sizes.
- Check backend subscription and broadcast logic.

**Section sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [useWebSocket.ts:23-32](file://frontend/src/hooks/useWebSocket.ts#L23-L32)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)

### Configuration Troubleshooting
- Validate environment variables via settings loading.
- Confirm default values and required fields.
- Use .env file encoding and path correctness.

**Section sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)

### Environment Variable Validation
- Cross-check backend host/port and database URL.
- Ensure Telegram token/chat ID are set for notifications.
- Verify trading parameters thresholds and ratios.

**Section sources**
- [config.py:25-40](file://backend/app/config.py#L25-L40)

### Dependency Resolution
- Pin compatible versions as per requirements.
- Resolve conflicts between httpx/aiohttp/websockets.
- Ensure pydantic-settings aligns with pydantic version.

**Section sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

### Diagnostic Commands
- Health checks: GET endpoints for root and health status.
- WebSocket diagnostics: confirm subscription and keepalive.
- Database diagnostics: verify table creation and session usage.

**Section sources**
- [main.py:73-90](file://backend/app/main.py#L73-L90)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [database.py:30-34](file://backend/app/database.py#L30-L34)

### Log Analysis Techniques
- Filter by module names (exchange, strategy, bot engine).
- Correlate timestamps across components for causality.
- Track state transitions and error backoffs.

**Section sources**
- [main.py:16-22](file://backend/app/main.py#L16-L22)
- [engine.py:157-161](file://backend/app/bot/engine.py#L157-L161)

### Escalation Procedures for Complex Issues
- Capture full stack traces and timestamps.
- Isolate exchange-specific vs. strategy-specific failures.
- Perform staged rollbacks and disable notifications temporarily.

**Section sources**
- [engine.py:157-161](file://backend/app/bot/engine.py#L157-L161)
- [telegram.py:33-56](file://backend/app/notifications/telegram.py#L33-L56)

## Conclusion
This guide consolidates actionable steps to diagnose and resolve common issues across the backend, exchanges, strategies, and frontend. By validating configurations, monitoring logs, and applying targeted fixes, most problems can be resolved quickly. For persistent issues, escalate with detailed logs and isolation evidence.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Frequently Asked Questions
- Why am I not seeing trades in the dashboard?
  - Ensure WebSocket connection is established and messages are being sent.
- Why does the bot stop after an error?
  - The engine logs the error and back off; check logs and resume after fixing root cause.
- Are funding windows strict?
  - Entry and exit windows are calculated precisely; ensure sufficient time before/after funding.
- Can I run with mocked exchanges?
  - Yes, CoinSwitch mock is enabled by default for development.

**Section sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [engine.py:157-161](file://backend/app/bot/engine.py#L157-L161)
- [funding_monitor.py:125-157](file://backend/app/strategy/funding_monitor.py#L125-L157)
- [coinswitch_mock.py:20-81](file://backend/app/exchanges/coinswitch_mock.py#L20-L81)