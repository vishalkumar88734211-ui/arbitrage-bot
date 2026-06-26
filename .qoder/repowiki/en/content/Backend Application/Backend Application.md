# Backend Application

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [config.py](file://backend/app/config.py)
- [database.py](file://backend/app/database.py)
- [models.py](file://backend/app/models.py)
- [schemas.py](file://backend/app/schemas.py)
- [routes.py](file://backend/app/api/routes.py)
- [state.py](file://backend/app/bot/state.py)
- [engine.py](file://backend/app/bot/engine.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [telegram.py](file://backend/app/notifications/telegram.py)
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
This document describes the backend architecture of a FastAPI-based crypto arbitrage trading bot. It covers application initialization and lifespan management, dependency injection patterns, the bot engine lifecycle and state machine, API endpoints and WebSocket real-time updates, database integration with SQLAlchemy ORM, configuration and logging, and error handling strategies. The system orchestrates simultaneous trading across two perpetual futures exchanges, enforces risk rules, and streams live state to a React dashboard.

## Project Structure
The backend is organized into cohesive layers:
- Application entry and lifecycle: FastAPI app, lifespan, logging, and server startup
- API layer: REST endpoints and WebSocket handlers
- Bot engine: main orchestration loop, state management, and notifications
- Strategies: arbitrage logic, funding windows, and risk management
- Exchanges: unified adapter interface and exchange-specific implementations
- Persistence: SQLAlchemy ORM models and async database utilities
- Configuration and schemas: typed settings and Pydantic models

```mermaid
graph TB
subgraph "App"
M["main.py"]
CFG["config.py"]
DB["database.py"]
MD["models.py"]
SCH["schemas.py"]
RT["api/routes.py"]
end
subgraph "Bot"
ST["bot/state.py"]
ENG["bot/engine.py"]
end
subgraph "Strategies"
ARB["strategy/arbitrage.py"]
FM["strategy/funding_monitor.py"]
RM["strategy/risk_manager.py"]
end
subgraph "Exchanges"
BASE["exchanges/base.py"]
DEX["exchanges/delta_exchange.py"]
end
subgraph "Notifications"
TG["notifications/telegram.py"]
end
M --> RT
M --> DB
M --> ENG
RT --> DB
RT --> ST
ENG --> ARB
ENG --> FM
ENG --> RM
ENG --> ST
ENG --> TG
ARB --> RM
ARB --> FM
ARB --> DEX
ARB --> MD
DEX --> BASE
```

**Diagram sources**
- [main.py:52-71](file://backend/app/main.py#L52-L71)
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [database.py:10-27](file://backend/app/database.py#L10-L27)
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- [telegram.py:15-32](file://backend/app/notifications/telegram.py#L15-L32)

**Section sources**
- [main.py:52-71](file://backend/app/main.py#L52-L71)
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [database.py:10-27](file://backend/app/database.py#L10-L27)
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- [telegram.py:15-32](file://backend/app/notifications/telegram.py#L15-L32)

## Core Components
- Application entry and lifespan: initializes logging, database, and bot engine; registers routes; exposes health checks
- Configuration: typed settings loaded from environment variables
- Database: async SQLAlchemy setup with SQLite and dependency-provided sessions
- Models: ORM definitions for trades and daily summaries
- API routes: REST endpoints for portfolio, trades, running trades, bot status, and controls; WebSocket streaming
- Bot state: thread-safe singleton managing runtime state and WebSocket subscriptions
- Bot engine: main loop coordinating scanning, entries, exits, portfolio updates, and notifications
- Strategies: arbitrage coordination, funding window gating, and risk enforcement
- Exchanges: unified interface and Delta Exchange implementation
- Notifications: Telegram alerts for events and errors

**Section sources**
- [main.py:28-50](file://backend/app/main.py#L28-L50)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [database.py:15-45](file://backend/app/database.py#L15-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)

## Architecture Overview
The backend follows a layered architecture:
- FastAPI application with lifespan-managed initialization
- Dependency injection via a session factory and global bot engine setter
- Strategy-driven trading orchestrated by the bot engine
- Real-time state streaming via WebSocket queues
- Persistent state via SQLAlchemy ORM

```mermaid
graph TB
Client["Dashboard UI"] --> API["FastAPI Routes"]
API --> DB["SQLAlchemy ORM"]
API --> WS["WebSocket Endpoint"]
API --> State["Bot State"]
State --> WS
Engine["Bot Engine"] --> State
Engine --> Strat["Arbitrage Strategy"]
Strat --> Risk["Risk Manager"]
Strat --> Fund["Funding Monitor"]
Strat --> Ex1["Delta Exchange Adapter"]
Strat --> Ex2["CoinSwitch Mock Adapter"]
Engine --> Notif["Telegram Notifier"]
```

**Diagram sources**
- [main.py:52-71](file://backend/app/main.py#L52-L71)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [telegram.py:15-32](file://backend/app/notifications/telegram.py#L15-L32)
- [database.py:36-45](file://backend/app/database.py#L36-L45)

## Detailed Component Analysis

### Application Initialization and Lifespan
- Logging is configured at module level with a standard format
- Database initialization occurs during startup
- The bot engine is instantiated and registered globally for API control endpoints
- Health checks expose application readiness and bot status
- Uvicorn server runs with host/port from settings

```mermaid
sequenceDiagram
participant Proc as "Process"
participant Lifespan as "lifespan()"
participant DB as "init_db()"
participant Engine as "BotEngine()"
participant Router as "include_router(router)"
participant Health as "GET /health"
Proc->>Lifespan : "startup"
Lifespan->>DB : "initialize tables"
Lifespan->>Engine : "create instance"
Lifespan-->>Proc : "yield"
Proc->>Health : "probe"
Health-->>Proc : "{status, bot_status}"
Proc->>Lifespan : "shutdown"
Lifespan->>Engine : "cleanup()"
```

**Diagram sources**
- [main.py:28-50](file://backend/app/main.py#L28-L50)
- [database.py:30-34](file://backend/app/database.py#L30-L34)
- [engine.py:294-300](file://backend/app/bot/engine.py#L294-L300)

**Section sources**
- [main.py:16-22](file://backend/app/main.py#L16-L22)
- [main.py:34-49](file://backend/app/main.py#L34-L49)
- [main.py:83-89](file://backend/app/main.py#L83-L89)
- [main.py:92-100](file://backend/app/main.py#L92-L100)

### Dependency Injection Patterns
- Database session dependency: an async generator yields a scoped session and commits or rolls back on exceptions
- Global bot engine setter: API routes receive a reference to the engine for control operations
- Configuration dependency: settings are imported globally and consumed by engines, strategies, and exchanges

```mermaid
flowchart TD
Start(["Route Handler"]) --> GetDB["Depends(get_db)"]
GetDB --> Session["AsyncSession"]
Session --> Commit{"Exception?"}
Commit --> |No| CommitOK["commit()"]
Commit --> |Yes| Rollback["rollback()"]
CommitOK --> Return["Return Response"]
Rollback --> Raise["re-raise"]
```

**Diagram sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [database.py:36-45](file://backend/app/database.py#L36-L45)

**Section sources**
- [routes.py:13-14](file://backend/app/api/routes.py#L13-L14)
- [routes.py:32-36](file://backend/app/api/routes.py#L32-L36)
- [database.py:36-45](file://backend/app/database.py#L36-L45)

### Bot Engine Architecture and State Machine
- Lifecycle: start, pause, resume, stop, emergency close
- Main loop: periodic scans, portfolio updates, exit checks, entry checks, state broadcasts, and error backoff
- State machine: STOPPED → RUNNING → PAUSED and back
- Notifications: Telegram alerts for lifecycle and errors
- Daily profit tracking resets at UTC midnight

```mermaid
stateDiagram-v2
[*] --> STOPPED
STOPPED --> RUNNING : "start()"
RUNNING --> PAUSED : "pause()"
PAUSED --> RUNNING : "resume()"
RUNNING --> STOPPED : "stop()"
PAUSED --> STOPPED : "stop()"
note right of RUNNING
Main loop :
- update portfolio
- check exits
- check entries
- broadcast state
- sleep(10s)
end note
```

**Diagram sources**
- [state.py:16-21](file://backend/app/bot/state.py#L16-L21)
- [engine.py:65-103](file://backend/app/bot/engine.py#L65-L103)
- [engine.py:122-164](file://backend/app/bot/engine.py#L122-L164)

**Section sources**
- [engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [engine.py:65-103](file://backend/app/bot/engine.py#L65-L103)
- [engine.py:122-164](file://backend/app/bot/engine.py#L122-L164)
- [state.py:46-107](file://backend/app/bot/state.py#L46-L107)

### API Endpoints and WebSocket Communication
- REST endpoints:
  - GET /api/portfolio: current portfolio snapshot
  - GET /api/trades: recent closed trades from DB
  - GET /api/running: active trades from state
  - GET /api/status: bot status and uptime
  - POST /api/bot/start, /pause, /resume, /emergency-close, /stop: control the engine
- WebSocket endpoint:
  - Subscribes via state queue
  - Streams portfolio, status, running trade, and recent trades
  - Sends keepalive ping messages

```mermaid
sequenceDiagram
participant UI as "Dashboard"
participant WS as "WebSocket /ws"
participant State as "bot_state"
participant Engine as "BotEngine"
UI->>WS : "connect()"
WS->>State : "subscribe_ws()"
WS-->>UI : "initial portfolio/status/trades"
Engine->>State : "broadcast_ws(...)"
State-->>WS : "queue.get()"
WS-->>UI : "send_json(message)"
WS-->>UI : "ping (keepalive)"
UI->>WS : "disconnect"
WS->>State : "unsubscribe_ws(queue)"
```

**Diagram sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)

**Section sources**
- [routes.py:41-61](file://backend/app/api/routes.py#L41-L61)
- [routes.py:67-82](file://backend/app/api/routes.py#L67-L82)
- [routes.py:87-172](file://backend/app/api/routes.py#L87-L172)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

### Database Integration and Trade Data Persistence
- Async SQLAlchemy engine and session factory
- ORM models for trades and daily summaries
- Trade entry persisted on successful simultaneous orders
- Trade exit updates on closure with PnL calculation
- Query patterns: filtered by status and ordered by timestamps

```mermaid
erDiagram
TRADE {
int id PK
string coin
datetime entry_time
datetime exit_time
float delta_entry_price
float coinswitch_entry_price
float delta_exit_price
float coinswitch_exit_price
float quantity
int leverage
float notional_value
string direction
float funding_received
float fees_paid
float net_profit
enum status
}
DAILY_SUMMARY {
int id PK
string date UK
int total_trades
int winning_trades
int losing_trades
float total_profit
float total_fees
float total_funding
}
```

**Diagram sources**
- [models.py:19-73](file://backend/app/models.py#L19-L73)

**Section sources**
- [database.py:15-45](file://backend/app/database.py#L15-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [arbitrage.py:288-307](file://backend/app/strategy/arbitrage.py#L288-L307)
- [arbitrage.py:308-334](file://backend/app/strategy/arbitrage.py#L308-L334)
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)

### Exchange Adapters and Strategy Coordination
- Unified exchange interface defines market data and order operations
- Delta Exchange adapter implements REST API with HMAC signing and product caching
- Strategy coordinates scanning, validation, simultaneous order execution, and PnL calculation
- Funding monitor gates entries/exits around funding times
- Risk manager enforces thresholds, balances, leverage, and partial-fill handling

```mermaid
classDiagram
class BaseExchange {
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
}
class DeltaExchange {
-base_url
-api_key
-api_secret
-_client
-_symbols_cache
-_product_map
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(...) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
+close()
}
class ArbitrageStrategy {
+scan_opportunities() list
+execute_entry(symbol, params) dict?
+execute_exit(symbol) dict?
+get_active_trades() dict
+has_active_trade(symbol) bool
}
class FundingMonitor {
+should_enter(symbol) (bool, str)
+should_exit(symbol) (bool, str)
+get_next_funding_time(symbol) datetime?
}
class RiskManager {
+validate_trade(symbol, delta_price, cs_price) (bool, str, dict)
+emergency_close_all() (bool, str)
+handle_partial_fill(exchange, symbol, filled_qty, requested_qty) (bool, str)
}
BaseExchange <|-- DeltaExchange
ArbitrageStrategy --> BaseExchange : "uses"
ArbitrageStrategy --> FundingMonitor : "uses"
ArbitrageStrategy --> RiskManager : "uses"
FundingMonitor --> BaseExchange : "reads"
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [arbitrage.py:52-89](file://backend/app/strategy/arbitrage.py#L52-L89)
- [arbitrage.py:90-189](file://backend/app/strategy/arbitrage.py#L90-L189)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [funding_monitor.py:125-157](file://backend/app/strategy/funding_monitor.py#L125-L157)
- [risk_manager.py:133-193](file://backend/app/strategy/risk_manager.py#L133-L193)

### Configuration Management and Logging
- Settings loaded from environment variables with pydantic-settings
- Logging configured at INFO level with process metadata
- Environment variables include exchange credentials, Telegram tokens, database URL, trading parameters, and server host/port

**Section sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [main.py:16-22](file://backend/app/main.py#L16-L22)

### Error Handling Strategies
- Engine loop catches exceptions, logs, sets last error, notifies Telegram, and backoffs
- Route handlers wrap database operations with commit/rollback semantics
- Exchange adapters convert HTTP errors into structured logs and safe defaults
- Risk manager centralizes validation and partial-fill handling

**Section sources**
- [engine.py:157-161](file://backend/app/bot/engine.py#L157-L161)
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [delta_exchange.py:94-99](file://backend/app/exchanges/delta_exchange.py#L94-L99)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

## Dependency Analysis
- Coupling:
  - API routes depend on bot state and database session
  - Bot engine depends on strategies, exchanges, and notifier
  - Strategies depend on risk manager and funding monitor
  - Exchanges depend on configuration and HTTP client
- Cohesion:
  - Each module encapsulates a single responsibility (routing, state, engine, strategy, exchange, persistence)
- External dependencies:
  - FastAPI, httpx, SQLAlchemy aiosqlite, pydantic-settings

```mermaid
graph LR
API["api/routes.py"] --> DB["database.py"]
API --> STATE["bot/state.py"]
API --> MODELS["models.py"]
ENGINE["bot/engine.py"] --> STRAT["strategy/arbitrage.py"]
ENGINE --> RISK["strategy/risk_manager.py"]
ENGINE --> FUND["strategy/funding_monitor.py"]
ENGINE --> EX["exchanges/delta_exchange.py"]
STRAT --> RISK
STRAT --> FUND
STRAT --> EX
EX --> BASE["exchanges/base.py"]
ENGINE --> NOTIF["notifications/telegram.py"]
```

**Diagram sources**
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [telegram.py:15-32](file://backend/app/notifications/telegram.py#L15-L32)
- [database.py:15-27](file://backend/app/database.py#L15-L27)
- [models.py:19-58](file://backend/app/models.py#L19-L58)

**Section sources**
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [telegram.py:15-32](file://backend/app/notifications/telegram.py#L15-L32)
- [database.py:15-27](file://backend/app/database.py#L15-L27)
- [models.py:19-58](file://backend/app/models.py#L19-L58)

## Performance Considerations
- Asynchronous I/O: HTTP clients and database sessions are async to minimize blocking
- Parallelism: simultaneous order placement uses concurrent calls to reduce latency
- Efficient queries: database queries filter by status and order by descending timestamps
- State broadcasting: queue-based WebSocket updates prevent blocking the main loop
- Backoff on errors: main loop sleeps after exceptions to avoid tight error loops

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health checks: use endpoints to confirm readiness and bot status
- Logs: review INFO-level logs for startup, shutdown, and runtime events
- Database: ensure tables are created and sessions commit/rollback properly
- Exchanges: verify API keys and connectivity; check HTTP errors and signatures
- WebSocket: confirm subscription/unsubscription and keepalive behavior
- Telegram: validate bot token and chat ID; ensure network access for outbound requests

**Section sources**
- [main.py:83-89](file://backend/app/main.py#L83-L89)
- [main.py:16-22](file://backend/app/main.py#L16-L22)
- [database.py:36-45](file://backend/app/database.py#L36-L45)
- [delta_exchange.py:94-99](file://backend/app/exchanges/delta_exchange.py#L94-L99)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [telegram.py:33-56](file://backend/app/notifications/telegram.py#L33-L56)

## Conclusion
The backend provides a robust, modular foundation for a crypto arbitrage bot. It integrates FastAPI, asynchronous database operations, a stateful engine with a clear lifecycle, and real-time dashboards via WebSocket. Risk controls, funding-aware timing, and persistent trade records form a complete trading ecosystem suitable for deployment with proper environment configuration and monitoring.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Configuration reference: environment variables for exchange credentials, Telegram, database URL, trading parameters, and server settings
- API reference: endpoints for portfolio, trades, running trades, status, controls, and WebSocket streaming

**Section sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [routes.py:41-172](file://backend/app/api/routes.py#L41-L172)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)