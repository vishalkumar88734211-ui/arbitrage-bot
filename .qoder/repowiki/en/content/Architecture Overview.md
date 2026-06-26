# Architecture Overview

<cite>
**Referenced Files in This Document**
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/routes.py](file://backend/app/api/routes.py)
- [backend/app/bot/engine.py](file://backend/app/bot/engine.py)
- [backend/app/bot/state.py](file://backend/app/bot/state.py)
- [backend/app/exchanges/base.py](file://backend/app/exchanges/base.py)
- [backend/app/exchanges/delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [backend/app/exchanges/coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [backend/app/strategy/arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [backend/app/strategy/funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [backend/app/strategy/risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [backend/app/notifications/telegram.py](file://backend/app/notifications/telegram.py)
- [backend/app/database.py](file://backend/app/database.py)
- [backend/app/models.py](file://backend/app/models.py)
- [backend/app/config.py](file://backend/app/config.py)
- [frontend/src/App.tsx](file://frontend/src/App.tsx)
- [frontend/src/hooks/useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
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

## Introduction
This document describes the architecture of a crypto funding-rate arbitrage bot system. It is an event-driven microservice-style system composed of:
- A backend service exposing REST and WebSocket endpoints
- An asynchronous bot engine orchestrating scanning, entry/exit, and monitoring
- Exchange adapters implementing a common interface
- Strategy components enforcing risk and timing rules
- A frontend dashboard providing real-time monitoring and control

The system emphasizes separation of concerns, with the bot engine coordinating trading activities and the frontend delivering live updates and controls.

## Project Structure
The repository is organized into a backend and a frontend:
- Backend: FastAPI application, bot engine, exchange adapters, strategies, notifications, database, configuration, and API routes
- Frontend: React TypeScript SPA with WebSocket hooks and dashboard components

```mermaid
graph TB
subgraph "Backend"
M["main.py<br/>FastAPI app + lifespan"]
R["api/routes.py<br/>REST + WebSocket"]
E["bot/engine.py<br/>BotEngine"]
S["bot/state.py<br/>BotState"]
X1["exchanges/delta_exchange.py<br/>DeltaExchange"]
X2["exchanges/coinswitch_mock.py<br/>CoinSwitchMock"]
XB["exchanges/base.py<br/>BaseExchange"]
ARB["strategy/arbitrage.py<br/>ArbitrageStrategy"]
FM["strategy/funding_monitor.py<br/>FundingMonitor"]
RM["strategy/risk_manager.py<br/>RiskManager"]
DB["database.py + models.py<br/>SQLite ORM"]
CFG["config.py<br/>Settings"]
TG["notifications/telegram.py<br/>TelegramNotifier"]
end
subgraph "Frontend"
APP["App.tsx<br/>Dashboard + WebSocket"]
WS["hooks/useWebSocket.ts<br/>WS Hook"]
end
APP --> R
WS --> R
R --> E
E --> ARB
E --> FM
E --> RM
E --> S
ARB --> X1
ARB --> X2
ARB --> RM
ARB --> FM
E --> TG
R --> DB
M --> R
M --> E
CFG --> E
CFG --> ARB
CFG --> RM
CFG --> X1
CFG --> X2
X1 --> XB
X2 --> XB
```

**Diagram sources**
- [backend/app/main.py:1-100](file://backend/app/main.py#L1-L100)
- [backend/app/api/routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [backend/app/bot/engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [backend/app/bot/state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [backend/app/exchanges/base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [backend/app/exchanges/delta_exchange.py:1-358](file://backend/app/exchanges/delta_exchange.py#L1-L358)
- [backend/app/exchanges/coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)
- [backend/app/strategy/arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [backend/app/strategy/funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [backend/app/strategy/risk_manager.py:1-255](file://backend/app/strategy/risk_manager.py#L1-L255)
- [backend/app/notifications/telegram.py:1-114](file://backend/app/notifications/telegram.py#L1-L114)
- [backend/app/database.py:1-45](file://backend/app/database.py#L1-L45)
- [backend/app/models.py:1-73](file://backend/app/models.py#L1-L73)
- [backend/app/config.py:1-45](file://backend/app/config.py#L1-L45)
- [frontend/src/App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [frontend/src/hooks/useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)

**Section sources**
- [backend/app/main.py:1-100](file://backend/app/main.py#L1-L100)
- [backend/app/api/routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [frontend/src/App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)

## Core Components
- Bot Engine: Asynchronous orchestrator managing scanning, entry/exit, portfolio updates, and broadcasting state to WebSocket clients
- Exchange Adapters: Implement a common interface to abstract Delta Exchange and a mock CoinSwitch adapter
- Strategy Components: Risk management, funding timing, and core arbitrage execution logic
- API Layer: REST endpoints for portfolio, trades, status, and bot controls; WebSocket endpoint for live updates
- State Management: Central runtime state with thread-safe access and WebSocket broadcasting
- Notifications: Telegram notifier for trade events and errors
- Database: Async SQLAlchemy models for trade persistence

**Section sources**
- [backend/app/bot/engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [backend/app/exchanges/base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [backend/app/strategy/arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [backend/app/api/routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [backend/app/bot/state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [backend/app/notifications/telegram.py:1-114](file://backend/app/notifications/telegram.py#L1-L114)
- [backend/app/database.py:1-45](file://backend/app/database.py#L1-L45)

## Architecture Overview
The system follows an event-driven microservice architecture:
- Event producers: Exchange adapters and bot engine
- Event consumers: Strategy components, state manager, and WebSocket subscribers
- Control plane: REST endpoints expose bot controls and read-only data
- Data plane: WebSocket streams live state to the dashboard

```mermaid
graph TB
subgraph "External Systems"
DEX["Delta Exchange API"]
MOCK["CoinSwitch Mock API"]
end
subgraph "Backend Service"
FE["FastAPI App"]
CTRL["REST Controllers"]
WS["WebSocket Endpoint"]
BE["BotEngine"]
ST["BotState"]
STR["Strategies"]
DB["Database"]
NT["Telegram Notifier"]
end
subgraph "Frontend Dashboard"
UI["React Dashboard"]
WSH["useWebSocket Hook"]
end
DEX --> |prices/positions/orders| BE
MOCK --> |prices/positions/orders| BE
BE --> |state updates| ST
BE --> |notifications| NT
BE --> |persist trades| DB
CTRL --> |portfolio/status/trades| UI
WS --> |live updates| UI
UI --> |bot controls| CTRL
WSH --> |subscribe| WS
```

**Diagram sources**
- [backend/app/bot/engine.py:122-163](file://backend/app/bot/engine.py#L122-L163)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [frontend/src/hooks/useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)

## Detailed Component Analysis

### Bot Engine
The BotEngine coordinates the trading loop:
- Initializes exchange adapters, strategies, and notifier
- Runs an async loop checking daily reset, portfolio, exits, entries, and broadcasts state
- Supports start/pause/resume/stop and emergency close
- Integrates with state for real-time updates

```mermaid
sequenceDiagram
participant FE as "FastAPI App"
participant CTRL as "REST Controllers"
participant BE as "BotEngine"
participant ARB as "ArbitrageStrategy"
participant FM as "FundingMonitor"
participant RM as "RiskManager"
participant EX1 as "DeltaExchange"
participant EX2 as "CoinSwitchMock"
participant ST as "BotState"
participant WS as "WebSocket Clients"
FE->>CTRL : POST /api/bot/start
CTRL->>BE : start()
BE->>BE : _main_loop()
BE->>BE : _update_portfolio()
BE->>EX1 : get_balance()
BE->>EX2 : get_balance()
BE->>ARB : scan_opportunities()
ARB->>EX1 : get_price()
ARB->>EX2 : get_price()
ARB->>RM : validate_trade()
ARB->>FM : should_enter()
alt Opportunity found
ARB->>EX1 : place_order()
ARB->>EX2 : place_order()
ARB->>ST : set_active_trade()
end
BE->>FM : should_exit()
alt Exit condition met
ARB->>EX1 : close_position()
ARB->>EX2 : close_position()
ARB->>ST : remove_active_trade()
ARB->>ST : add_completed_trade()
end
BE->>ST : broadcast_ws(portfolio,status,running_trade,trades)
ST->>WS : push updates
```

**Diagram sources**
- [backend/app/bot/engine.py:65-163](file://backend/app/bot/engine.py#L65-L163)
- [backend/app/strategy/arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [backend/app/strategy/risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [backend/app/strategy/funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)
- [backend/app/bot/state.py:158-170](file://backend/app/bot/state.py#L158-L170)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

**Section sources**
- [backend/app/bot/engine.py:22-163](file://backend/app/bot/engine.py#L22-L163)

### Exchange Adapters and Factory Pattern
Exchange adapters implement a common BaseExchange interface, enabling interchangeable implementations. The BotEngine constructs concrete adapters (DeltaExchange and CoinSwitchMock) and passes them to strategies.

```mermaid
classDiagram
class BaseExchange {
<<abstract>>
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
}
class DeltaExchange {
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
+close()
}
class CoinSwitchMock {
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
+close()
}
BaseExchange <|-- DeltaExchange
BaseExchange <|-- CoinSwitchMock
```

**Diagram sources**
- [backend/app/exchanges/base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [backend/app/exchanges/delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [backend/app/exchanges/coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

**Section sources**
- [backend/app/exchanges/base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [backend/app/exchanges/delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [backend/app/exchanges/coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

### Strategy Components and Observer Pattern
The strategies coordinate via the BotState and exchange adapters:
- RiskManager enforces pre-trade checks and partial-fill handling
- FundingMonitor determines entry/exit windows based on funding schedules
- ArbitrageStrategy orchestrates simultaneous orders and PnL calculation

```mermaid
flowchart TD
Start(["scan_opportunities"]) --> GetSyms["get_common_symbols()"]
GetSyms --> Loop["For each symbol"]
Loop --> Prices["fetch prices from both exchanges"]
Prices --> Validate["RiskManager.validate_trade()"]
Validate --> |valid| Funding["FundingMonitor.should_enter()"]
Validate --> |invalid| NextSym["next symbol"]
Funding --> |yes| Place["Place orders simultaneously"]
Funding --> |no| NextSym
Place --> Save["Persist trade entry"]
Save --> Done(["return opportunities"])
NextSym --> Loop
```

**Diagram sources**
- [backend/app/strategy/arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [backend/app/strategy/risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [backend/app/strategy/funding_monitor.py:125-142](file://backend/app/strategy/funding_monitor.py#L125-L142)

**Section sources**
- [backend/app/strategy/arbitrage.py:19-88](file://backend/app/strategy/arbitrage.py#L19-L88)
- [backend/app/strategy/risk_manager.py:14-192](file://backend/app/strategy/risk_manager.py#L14-L192)
- [backend/app/strategy/funding_monitor.py:14-156](file://backend/app/strategy/funding_monitor.py#L14-L156)

### API Layer and WebSocket Streaming
The API layer exposes:
- REST endpoints for portfolio, trades, running trades, and bot status
- Bot control endpoints (start, pause, resume, stop, emergency-close)
- WebSocket endpoint streaming portfolio, status, running trade, and recent trades

```mermaid
sequenceDiagram
participant UI as "Dashboard UI"
participant WS as "WebSocket Endpoint"
participant ST as "BotState"
participant BE as "BotEngine"
UI->>WS : connect ws : //.../api/ws
WS->>ST : subscribe_ws()
WS->>UI : send initial state (portfolio,status,trades)
loop Every cycle
BE->>ST : broadcast_ws(...)
ST->>WS : enqueue message
WS->>UI : push updates
end
UI->>WS : disconnect
WS->>ST : unsubscribe_ws()
```

**Diagram sources**
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [backend/app/bot/state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [frontend/src/App.tsx:58-83](file://frontend/src/App.tsx#L58-L83)
- [frontend/src/hooks/useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)

**Section sources**
- [backend/app/api/routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [backend/app/bot/state.py:46-207](file://backend/app/bot/state.py#L46-L207)
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [frontend/src/hooks/useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)

### Data Persistence and Models
Trades are persisted asynchronously using SQLAlchemy with an async engine and session factory. The Trade model captures entry/exit prices, quantities, leverage, notional, direction, PnL breakdown, and status.

```mermaid
erDiagram
TRADE {
integer id PK
string coin
timestamp entry_time
timestamp exit_time
float delta_entry_price
float coinswitch_entry_price
float delta_exit_price
float coinswitch_exit_price
float quantity
integer leverage
float notional_value
string direction
float funding_received
float fees_paid
float net_profit
enum status
}
DAILY_SUMMARY {
integer id PK
string date UK
integer total_trades
integer winning_trades
integer losing_trades
float total_profit
float total_fees
float total_funding
}
```

**Diagram sources**
- [backend/app/models.py:19-73](file://backend/app/models.py#L19-L73)
- [backend/app/database.py:15-45](file://backend/app/database.py#L15-L45)

**Section sources**
- [backend/app/models.py:19-73](file://backend/app/models.py#L19-L73)
- [backend/app/database.py:15-45](file://backend/app/database.py#L15-L45)

## Dependency Analysis
Key dependencies and integration patterns:
- Event-driven orchestration: BotEngine drives state transitions and emits updates
- Strategy pattern: RiskManager, FundingMonitor, and ArbitrageStrategy encapsulate policies
- Observer pattern: BotState notifies WebSocket subscribers
- Factory pattern: BotEngine composes exchange adapters via BaseExchange interface
- REST + WebSocket: API layer decouples control and observation from execution

```mermaid
graph LR
BE["BotEngine"] --> ARB["ArbitrageStrategy"]
BE --> FM["FundingMonitor"]
BE --> RM["RiskManager"]
ARB --> X1["DeltaExchange"]
ARB --> X2["CoinSwitchMock"]
BE --> ST["BotState"]
ST --> WS["WebSocket Endpoint"]
CTRL["REST Controllers"] --> ST
CTRL --> DB["Database"]
BE --> DB
BE --> TG["TelegramNotifier"]
```

**Diagram sources**
- [backend/app/bot/engine.py:34-56](file://backend/app/bot/engine.py#L34-L56)
- [backend/app/strategy/arbitrage.py:31-42](file://backend/app/strategy/arbitrage.py#L31-L42)
- [backend/app/bot/state.py:158-170](file://backend/app/bot/state.py#L158-L170)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

**Section sources**
- [backend/app/bot/engine.py:34-56](file://backend/app/bot/engine.py#L34-L56)
- [backend/app/strategy/arbitrage.py:31-42](file://backend/app/strategy/arbitrage.py#L31-L42)
- [backend/app/bot/state.py:158-170](file://backend/app/bot/state.py#L158-L170)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

## Performance Considerations
- Asynchronous design: All I/O-bound operations (HTTP requests, DB sessions, WebSocket messaging) use async/await to maximize throughput
- Parallelism: Simultaneous order placement leverages concurrent execution to reduce latency
- Backoff on errors: The engine sleeps after exceptions to prevent tight loops under failure
- Efficient state broadcasting: Queue-based broadcasting avoids blocking and cleans stale subscribers
- Database efficiency: Batched reads/writes and minimal ORM overhead

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and diagnostics:
- Exchange connectivity failures: Validate API keys and network reachability; check exchange-specific error logs
- Insufficient balance: RiskManager enforces margin requirements; verify balances on both exchanges
- Partial fills: RiskManager handles partial fills by closing positions to maintain notional parity
- WebSocket disconnections: The frontend hook automatically reconnects; inspect browser console for WS errors
- Telegram notifications disabled: Ensure credentials are configured; notifier gracefully falls back when disabled

**Section sources**
- [backend/app/strategy/risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)
- [backend/app/notifications/telegram.py:33-56](file://backend/app/notifications/telegram.py#L33-L56)
- [frontend/src/hooks/useWebSocket.ts:34-50](file://frontend/src/hooks/useWebSocket.ts#L34-L50)

## Conclusion
The system employs a clean separation of concerns with an event-driven bot engine, pluggable exchange adapters, modular strategies, and a reactive frontend. The REST and WebSocket layers enable robust control and observability, while asynchronous primitives ensure efficient resource utilization. The architecture supports safe operation with risk controls, emergency procedures, and persistent trade records.