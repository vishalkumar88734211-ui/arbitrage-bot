# Bot Engine

<cite>
**Referenced Files in This Document**
- [engine.py](file://backend/app/bot/engine.py)
- [state.py](file://backend/app/bot/state.py)
- [routes.py](file://backend/app/api/routes.py)
- [main.py](file://backend/app/main.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [telegram.py](file://backend/app/notifications/telegram.py)
- [config.py](file://backend/app/config.py)
- [models.py](file://backend/app/models.py)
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
This document explains the bot engine architecture and lifecycle management for a funding arbitrage trading bot operating across two perpetual futures exchanges. It covers the state machine with SCANNING, ENTRY_PENDING, IN_POSITION, and EXIT_PENDING states, the main loop’s 10-second scanning intervals and asynchronous execution patterns, error handling, WebSocket broadcasting for real-time updates, state synchronization, and notification dispatch. It also documents the daily profit tracking system, capital management, and emergency protocols, with code example paths for initialization, state transitions, and integration with exchange adapters and strategy components.

## Project Structure
The backend is organized around a FastAPI application that initializes the bot engine and exposes REST and WebSocket endpoints for control and monitoring. The bot engine coordinates scanning, entry/exit timing, and state synchronization, integrating with exchange adapters, strategy components, and a notification service.

```mermaid
graph TB
subgraph "FastAPI App"
MAIN["main.py"]
ROUTES["api/routes.py"]
end
subgraph "Bot Engine"
ENGINE["bot/engine.py"]
STATE["bot/state.py"]
end
subgraph "Strategies"
STRAT["strategy/arbitrage.py"]
FM["strategy/funding_monitor.py"]
RM["strategy/risk_manager.py"]
end
subgraph "Exchanges"
BASE["exchanges/base.py"]
DEX["exchanges/delta_exchange.py"]
CS["exchanges/coinswitch_mock.py"]
end
subgraph "Notifications"
TG["notifications/telegram.py"]
end
subgraph "Persistence"
MODELS["models.py"]
CONFIG["config.py"]
end
MAIN --> ENGINE
MAIN --> ROUTES
ROUTES --> STATE
ENGINE --> STRAT
ENGINE --> FM
ENGINE --> RM
ENGINE --> DEX
ENGINE --> CS
ENGINE --> TG
STRAT --> MODELS
FM --> BASE
RM --> BASE
DEX --> BASE
CS --> BASE
ENGINE --> CONFIG
```

**Diagram sources**
- [main.py:28-50](file://backend/app/main.py#L28-L50)
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [engine.py:34-58](file://backend/app/bot/engine.py#L34-L58)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [config.py:9-45](file://backend/app/config.py#L9-L45)

**Section sources**
- [main.py:28-50](file://backend/app/main.py#L28-L50)
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)

## Core Components
- BotEngine: Orchestrates the main loop, state transitions, portfolio updates, entry/exit checks, WebSocket broadcasting, and daily profit tracking. It integrates exchange adapters, strategy components, and notifications.
- BotState: Singleton state container holding operational status, portfolio snapshot, active trades, completed trades, and WebSocket subscribers. Provides thread-safe access and broadcast capabilities.
- Strategies:
  - ArbitrageStrategy: Scans common symbols, validates trades, executes simultaneous orders, and calculates P&L.
  - FundingMonitor: Determines entry/exit windows based on funding schedules.
  - RiskManager: Validates price differences, computes position sizes, enforces capital ratios, and handles emergency close-all.
- Exchanges:
  - BaseExchange: Abstract interface for exchange adapters.
  - DeltaExchange: Real exchange adapter with HMAC authentication and REST endpoints.
  - CoinSwitchMock: Simulated exchange adapter for development and testing.
- Notifications: TelegramNotifier for trade alerts, errors, and daily summaries.
- Persistence: SQLAlchemy models for trades and daily summaries.
- Configuration: Settings for API keys, thresholds, and funding windows.

**Section sources**
- [engine.py:22-60](file://backend/app/bot/engine.py#L22-L60)
- [state.py:46-106](file://backend/app/bot/state.py#L46-L106)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [config.py:9-45](file://backend/app/config.py#L9-L45)

## Architecture Overview
The bot engine runs an asynchronous main loop that:
- Resets daily profit at midnight UTC.
- Skips execution when paused.
- Updates portfolio snapshots from both exchanges.
- Checks exits for active trades using funding monitors.
- Scans for new entries via the arbitrage strategy.
- Broadcasts state updates to WebSocket clients.
- Sleeps for 10 seconds between cycles.

```mermaid
sequenceDiagram
participant App as "FastAPI App"
participant Engine as "BotEngine"
participant Strat as "ArbitrageStrategy"
participant FM as "FundingMonitor"
participant RM as "RiskManager"
participant DEX as "DeltaExchange"
participant CS as "CoinSwitchMock"
participant WS as "WebSocket Clients"
participant TG as "TelegramNotifier"
App->>Engine : start()
Engine->>Engine : _main_loop()
loop Every 10 seconds
Engine->>Engine : _check_daily_reset()
Engine->>Engine : _update_portfolio()
Engine->>FM : should_exit(symbol)
alt Exit window active
Engine->>Strat : execute_exit(symbol)
Strat-->>Engine : exit_info
Engine->>Engine : update daily profit
Engine->>WS : broadcast state
Engine->>TG : notify trade closed
end
Engine->>Strat : scan_opportunities()
alt Opportunities found
Engine->>Strat : execute_entry(symbol, params)
Strat-->>Engine : trade_info
Engine->>WS : broadcast state
Engine->>TG : notify trade opened
end
Engine->>WS : broadcast state
Engine->>Engine : sleep(10)
end
```

**Diagram sources**
- [engine.py:122-163](file://backend/app/bot/engine.py#L122-L163)
- [engine.py:165-191](file://backend/app/bot/engine.py#L165-L191)
- [engine.py:192-228](file://backend/app/bot/engine.py#L192-L228)
- [engine.py:229-267](file://backend/app/bot/engine.py#L229-L267)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [funding_monitor.py:144-157](file://backend/app/strategy/funding_monitor.py#L144-L157)
- [telegram.py:33-114](file://backend/app/notifications/telegram.py#L33-L114)

## Detailed Component Analysis

### Bot Engine Lifecycle and State Machine
The engine implements a continuous loop with explicit state transitions:
- SCANNING: The engine scans for opportunities and updates state.
- ENTRY_PENDING: Strategy validates and places simultaneous orders; state reflects pending activity.
- IN_POSITION: Positions are open; engine monitors for exit conditions.
- EXIT_PENDING: Engine closes positions at exit window; updates P&L and history.

```mermaid
stateDiagram-v2
[*] --> SCANNING
SCANNING --> IN_POSITION : "opportunities found<br/>orders executed"
IN_POSITION --> EXIT_PENDING : "exit window active"
EXIT_PENDING --> SCANNING : "positions closed"
note right of SCANNING : "Paused state skips execution"
note right of IN_POSITION : "Active trades tracked"
note right of EXIT_PENDING : "Exit orders placed"
```

Operational states managed by the engine:
- RUNNING: Loop is active.
- PAUSED: Loop sleeps between scans.
- STOPPED: Loop terminated.

Key lifecycle methods:
- start(): Starts the loop and notifies via Telegram.
- pause()/resume(): Toggle paused state.
- stop(): Cancels the loop and cleans up.
- emergency_close(): Pauses state and closes all positions on both exchanges.

**Section sources**
- [engine.py:65-121](file://backend/app/bot/engine.py#L65-L121)
- [state.py:85-106](file://backend/app/bot/state.py#L85-L106)

### Main Loop Operation and Asynchronous Execution
- Interval: Sleeps for 10 seconds between scan cycles.
- Daily reset: Checks midnight UTC and sends daily summary via Telegram.
- Error handling: Catches exceptions, logs, sets last error, notifies, and backs off for 30 seconds.
- Portfolio update: Fetches balances and unrealized PnL from both exchanges.
- Exit checks: Iterates active trades and invokes funding monitor to decide exits.
- Entry checks: Scans opportunities, validates via risk manager, executes simultaneous orders, and updates state.

```mermaid
flowchart TD
Start(["Loop Start"]) --> Reset["Check daily reset"]
Reset --> Paused{"Bot paused?"}
Paused --> |Yes| Sleep5["Sleep 5s"] --> LoopEnd["Loop End"]
Paused --> |No| Portfolio["Update portfolio"]
Portfolio --> Exits["Check exits via FundingMonitor"]
Exits --> Entries["Scan entries via ArbitrageStrategy"]
Entries --> Broadcast["Broadcast state to WebSocket"]
Broadcast --> Sleep10["Sleep 10s"]
Sleep10 --> LoopEnd
LoopEnd --> Start
```

**Diagram sources**
- [engine.py:129-163](file://backend/app/bot/engine.py#L129-L163)
- [engine.py:165-191](file://backend/app/bot/engine.py#L165-L191)
- [engine.py:192-228](file://backend/app/bot/engine.py#L192-L228)
- [engine.py:229-267](file://backend/app/bot/engine.py#L229-L267)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)

**Section sources**
- [engine.py:122-163](file://backend/app/bot/engine.py#L122-L163)

### WebSocket Broadcasting and State Synchronization
- Subscription: Each WebSocket client subscribes via a queue; the state maintains a list of subscriber queues.
- Broadcast: On each loop cycle, the engine broadcasts portfolio, status, running trade, and recent trades.
- Keepalive: The WebSocket endpoint sends periodic ping messages to keep connections alive.

```mermaid
sequenceDiagram
participant Client as "Dashboard Client"
participant WS as "WebSocket Endpoint"
participant State as "BotState"
participant Engine as "BotEngine"
Client->>WS : Connect /ws
WS->>State : subscribe_ws()
State-->>WS : queue
WS->>Client : Send initial state (portfolio/status/trades/running_trade)
loop While connected
Engine->>State : broadcast_ws(...)
State-->>WS : push message
WS->>Client : send_json(message)
end
WS->>State : unsubscribe_ws(queue)
```

**Diagram sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)

**Section sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

### Daily Profit Tracking and Capital Management
- Daily profit tracking: Accumulates net profit from closed trades; resets at midnight UTC and sends a daily summary via Telegram.
- Capital management: RiskManager computes notional and leverage based on portfolio totals and configured capital ratio, reserves margin for fees/slippage, and caps leverage.

```mermaid
flowchart TD
Start(["Trade Closed"]) --> Update["Accumulate net_profit"]
Update --> Check{"Midnight UTC?"}
Check --> |No| End(["Wait"])
Check --> |Yes| Summary["Send daily summary via Telegram"]
Summary --> Reset["Reset daily_profit"]
Reset --> End
```

**Diagram sources**
- [engine.py:242-257](file://backend/app/bot/engine.py#L242-L257)
- [engine.py:281-292](file://backend/app/bot/engine.py#L281-L292)
- [risk_manager.py:98-125](file://backend/app/strategy/risk_manager.py#L98-L125)

**Section sources**
- [engine.py:242-257](file://backend/app/bot/engine.py#L242-L257)
- [engine.py:281-292](file://backend/app/bot/engine.py#L281-L292)
- [risk_manager.py:98-125](file://backend/app/strategy/risk_manager.py#L98-L125)

### Emergency Protocols
- emergency_close(): Pauses state, attempts to close all open positions on both exchanges, clears active trades from state, and notifies outcomes.

```mermaid
sequenceDiagram
participant API as "REST API"
participant Engine as "BotEngine"
participant RM as "RiskManager"
participant DEX as "DeltaExchange"
participant CS as "CoinSwitchMock"
participant State as "BotState"
participant TG as "TelegramNotifier"
API->>Engine : emergency_close()
Engine->>State : pause()
Engine->>RM : emergency_close_all()
RM->>DEX : close_position(symbol)
RM->>CS : close_position(symbol)
Engine->>State : remove_active_trade(symbol)
Engine->>TG : notify emergency outcome
Engine-->>API : success, message
```

**Diagram sources**
- [engine.py:104-121](file://backend/app/bot/engine.py#L104-L121)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)
- [state.py:128-134](file://backend/app/bot/state.py#L128-L134)

**Section sources**
- [engine.py:104-121](file://backend/app/bot/engine.py#L104-L121)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)

### Exchange Adapters and Strategy Integration
- ArbitrageStrategy:
  - Scans common symbols and compares prices.
  - Validates via RiskManager and FundingMonitor.
  - Executes simultaneous orders using asyncio.gather and handles partial fills.
  - Calculates P&L and persists trades to the database.
- FundingMonitor:
  - Computes entry/exit windows around funding times.
  - Ensures sufficient time to execute orders and checks funding schedules.
- RiskManager:
  - Connectivity checks, price difference validation, position sizing, notional matching, and emergency close-all.
- Exchange Adapters:
  - DeltaExchange: Real REST API with HMAC authentication and market data/order endpoints.
  - CoinSwitchMock: Simulated exchange for development and testing.

```mermaid
classDiagram
class BotEngine {
+start()
+pause()
+resume()
+stop()
+emergency_close()
+_main_loop()
+_update_portfolio()
+_check_entries()
+_check_exits()
+_broadcast_state()
+_check_daily_reset()
}
class ArbitrageStrategy {
+scan_opportunities()
+execute_entry(symbol, params)
+execute_exit(symbol)
+get_active_trades()
+has_active_trade(symbol)
}
class FundingMonitor {
+should_enter(symbol)
+should_exit(symbol)
+get_next_funding_time(symbol)
}
class RiskManager {
+validate_trade(symbol, delta_price, cs_price)
+emergency_close_all()
+calculate_position_size()
}
class BaseExchange {
<<abstract>>
+connect()
+get_balance()
+get_price(symbol)
+get_all_prices()
+get_funding_rate(symbol)
+get_next_funding_time(symbol)
+get_max_leverage(symbol)
+get_supported_symbols()
+place_order(symbol, side, quantity, leverage)
+close_position(symbol)
+get_open_positions()
+set_leverage(symbol, leverage)
}
class DeltaExchange
class CoinSwitchMock
BotEngine --> ArbitrageStrategy : "uses"
BotEngine --> FundingMonitor : "uses"
BotEngine --> RiskManager : "uses"
BotEngine --> DeltaExchange : "uses"
BotEngine --> CoinSwitchMock : "uses"
ArbitrageStrategy --> FundingMonitor : "uses"
ArbitrageStrategy --> RiskManager : "uses"
DeltaExchange --|> BaseExchange
CoinSwitchMock --|> BaseExchange
```

**Diagram sources**
- [engine.py:34-58](file://backend/app/bot/engine.py#L34-L58)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

**Section sources**
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [funding_monitor.py:125-157](file://backend/app/strategy/funding_monitor.py#L125-L157)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [delta_exchange.py:101-136](file://backend/app/exchanges/delta_exchange.py#L101-L136)
- [coinswitch_mock.py:77-92](file://backend/app/exchanges/coinswitch_mock.py#L77-L92)

### Notification Dispatch
- TelegramNotifier:
  - Sends trade opened/closed alerts, error notifications, and daily summaries.
  - Disabled if credentials are missing; otherwise posts to Telegram Bot API.

**Section sources**
- [telegram.py:33-114](file://backend/app/notifications/telegram.py#L33-L114)

## Dependency Analysis
The bot engine depends on:
- Strategy components for trade orchestration and risk control.
- Exchange adapters for market data and order execution.
- State for runtime data and WebSocket subscriptions.
- Notifications for operational and trade alerts.
- Configuration for thresholds and funding windows.
- Database models for persistence.

```mermaid
graph LR
ENGINE["BotEngine"] --> STRAT["ArbitrageStrategy"]
ENGINE --> FM["FundingMonitor"]
ENGINE --> RM["RiskManager"]
ENGINE --> DEX["DeltaExchange"]
ENGINE --> CS["CoinSwitchMock"]
ENGINE --> STATE["BotState"]
ENGINE --> TG["TelegramNotifier"]
STRAT --> MODELS["Trade Model"]
FM --> BASE["BaseExchange"]
RM --> BASE
DEX --> BASE
CS --> BASE
ENGINE --> CONFIG["Settings"]
```

**Diagram sources**
- [engine.py:34-58](file://backend/app/bot/engine.py#L34-L58)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [config.py:9-45](file://backend/app/config.py#L9-L45)

**Section sources**
- [engine.py:34-58](file://backend/app/bot/engine.py#L34-L58)

## Performance Considerations
- Asynchronous I/O: Uses asyncio.gather for simultaneous order placement and httpx.AsyncClient for REST calls to minimize latency.
- Balanced sleep intervals: 10 seconds between scans allows frequent monitoring without overloading exchanges or the network.
- Error backoff: On loop errors, the engine waits 30 seconds to avoid rapid retries.
- Partial fill handling: Closes partial positions to prevent notional mismatches and reduce risk.
- Efficient state updates: Broadcasts only essential data to WebSocket clients.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health checks:
  - Root endpoint returns application metadata.
  - Health endpoint confirms bot engine availability.
- Logging:
  - Comprehensive logging for errors, warnings, and informational events.
- Error handling in main loop:
  - Exceptions are caught, logged, last error stored, and Telegram notified; then back off for 30 seconds.
- WebSocket connectivity:
  - The endpoint sends keepalive ping messages; disconnects are handled gracefully.
- Exchange connectivity:
  - RiskManager checks connectivity before validating trades; failures are reported with reasons.
- Emergency close:
  - Attempts to close all positions on both exchanges; aggregates errors and notifies outcomes.

**Section sources**
- [main.py:73-90](file://backend/app/main.py#L73-L90)
- [engine.py:154-162](file://backend/app/bot/engine.py#L154-L162)
- [routes.py:213-221](file://backend/app/api/routes.py#L213-L221)
- [risk_manager.py:33-49](file://backend/app/strategy/risk_manager.py#L33-L49)
- [engine.py:104-121](file://backend/app/bot/engine.py#L104-L121)

## Conclusion
The bot engine implements a robust, asynchronous trading loop with clear state transitions, comprehensive risk management, and real-time state synchronization via WebSocket. It integrates exchange adapters, strategy components, and notifications to deliver a production-ready framework for funding arbitrage. The design emphasizes safety through emergency protocols, partial fill handling, and daily profit tracking, while maintaining efficient asynchronous execution and resilient error handling.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Example Paths
- Engine initialization and lifecycle:
  - [main.py:38-39](file://backend/app/main.py#L38-L39)
  - [engine.py:65-121](file://backend/app/bot/engine.py#L65-L121)
- State transitions:
  - [state.py:85-106](file://backend/app/bot/state.py#L85-L106)
  - [engine.py:129-163](file://backend/app/bot/engine.py#L129-L163)
- Strategy integration:
  - [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
  - [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
  - [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- Exchange adapters:
  - [delta_exchange.py:101-136](file://backend/app/exchanges/delta_exchange.py#L101-L136)
  - [coinswitch_mock.py:77-92](file://backend/app/exchanges/coinswitch_mock.py#L77-L92)
- WebSocket and notifications:
  - [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
  - [telegram.py:33-114](file://backend/app/notifications/telegram.py#L33-L114)
- Configuration:
  - [config.py:28-32](file://backend/app/config.py#L28-L32)