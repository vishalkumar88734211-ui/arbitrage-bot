# Arbitrage Strategy

<cite>
**Referenced Files in This Document**
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [engine.py](file://backend/app/bot/engine.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [models.py](file://backend/app/models.py)
- [database.py](file://backend/app/database.py)
- [config.py](file://backend/app/config.py)
- [state.py](file://backend/app/bot/state.py)
- [telegram.py](file://backend/app/notifications/telegram.py)
- [routes.py](file://backend/app/api/routes.py)
- [main.py](file://backend/app/main.py)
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
This document provides comprehensive documentation for the ArbitrageStrategy component, focusing on the core arbitrage detection algorithm, simultaneous order execution, and end-to-end trade lifecycle. It explains how the system scans for common symbols across exchanges, compares prices, validates trades via risk management, executes simultaneous orders, monitors positions, and closes them at exit windows. It also covers PnL calculation methodology, trade persistence, database integration patterns, configuration options, and performance optimization techniques.

## Project Structure
The arbitrage bot is organized around a modular architecture:
- Strategy layer: ArbitrageStrategy orchestrates scanning, validation, entry/exit execution, and PnL calculation.
- Risk and funding: RiskManager enforces capital and price-difference thresholds; FundingMonitor determines optimal entry/exit windows aligned with funding events.
- Exchanges: BaseExchange defines the unified interface; DeltaExchange and CoinSwitchMock implement exchange-specific logic.
- Persistence: SQLAlchemy models and async database integration store trade records.
- Runtime: BotEngine coordinates the main loop, state management, notifications, and WebSocket broadcasting.
- API: FastAPI exposes endpoints and WebSocket for dashboard integration.

```mermaid
graph TB
subgraph "Strategy Layer"
AS["ArbitrageStrategy"]
RM["RiskManager"]
FM["FundingMonitor"]
end
subgraph "Exchanges"
BE["BaseExchange"]
DE["DeltaExchange"]
CM["CoinSwitchMock"]
end
subgraph "Runtime"
BEng["BotEngine"]
BS["BotState"]
TN["TelegramNotifier"]
end
subgraph "Persistence"
DB["AsyncSessionLocal"]
M["Trade Model"]
end
subgraph "API"
APIR["Routes"]
APP["FastAPI App"]
end
AS --> RM
AS --> FM
AS --> DE
AS --> CM
BEng --> AS
BEng --> TN
BEng --> BS
APIR --> BEng
APP --> APIR
AS --> DB
DB --> M
DE --> BE
CM --> BE
```

**Diagram sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [main.py:28-100](file://backend/app/main.py#L28-L100)
- [database.py:15-45](file://backend/app/database.py#L15-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

**Section sources**
- [main.py:28-100](file://backend/app/main.py#L28-L100)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)

## Core Components
- ArbitrageStrategy: Central orchestrator for scanning, validating, executing, and exiting trades; maintains active trades and persists entries/exits.
- RiskManager: Validates price differences, calculates position sizes, checks balances, and handles partial fills and emergency closures.
- FundingMonitor: Determines entry/exit windows based on funding schedules and time thresholds.
- Exchange Adapters: DeltaExchange and CoinSwitchMock implement BaseExchange to unify order placement, price retrieval, and position management.
- BotEngine: Runs the main loop, coordinates scanning and execution phases, updates state, and notifies via Telegram.
- Persistence: SQLAlchemy models and async sessions manage trade records and daily summaries.
- API and State: FastAPI routes expose bot controls and real-time data; BotState centralizes runtime state and WebSocket broadcasting.

**Section sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [database.py:15-45](file://backend/app/database.py#L15-L45)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)

## Architecture Overview
The system follows a layered architecture:
- Strategy orchestrates trade lifecycle.
- Risk and funding gates enforce safety and timing.
- Exchange adapters abstract API specifics behind a common interface.
- Runtime engine coordinates loops, state, and notifications.
- API layer exposes controls and live data.

```mermaid
sequenceDiagram
participant Loop as "BotEngine._main_loop"
participant Strat as "ArbitrageStrategy"
participant Risk as "RiskManager"
participant Fund as "FundingMonitor"
participant Ex1 as "DeltaExchange"
participant Ex2 as "CoinSwitchMock"
participant DB as "AsyncSessionLocal"
participant State as "BotState"
participant Notif as "TelegramNotifier"
Loop->>Strat : scan_opportunities()
Strat->>Ex1 : get_supported_symbols(), get_price()
Strat->>Ex2 : get_supported_symbols(), get_price()
Strat->>Risk : validate_trade(symbol, delta_price, cs_price)
Risk-->>Strat : trade_params (direction, notional, leverage, quantities)
Strat->>Fund : should_enter(symbol)
Fund-->>Strat : should_enter, reason
Strat->>Strat : execute_entry(symbol, params)
Strat->>Ex1 : place_order(symbol, side, qty, leverage)
Strat->>Ex2 : place_order(symbol, side, qty, leverage)
Ex1-->>Strat : OrderResult
Ex2-->>Strat : OrderResult
Strat->>DB : save trade entry
Strat->>State : set_active_trade(symbol, info)
Strat->>Notif : send_trade_opened()
Loop->>Strat : get_active_trades()
Strat->>Fund : should_exit(symbol)
Fund-->>Strat : should_exit, reason
Strat->>Strat : execute_exit(symbol)
Strat->>Ex1 : close_position(symbol)
Strat->>Ex2 : close_position(symbol)
Ex1-->>Strat : OrderResult
Ex2-->>Strat : OrderResult
Strat->>DB : update trade exit + PnL
Strat->>State : remove_active_trade(symbol)
Strat->>Notif : send_trade_closed()
```

**Diagram sources**
- [engine.py:122-267](file://backend/app/bot/engine.py#L122-L267)
- [arbitrage.py:52-244](file://backend/app/strategy/arbitrage.py#L52-L244)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)
- [delta_exchange.py:267-326](file://backend/app/exchanges/delta_exchange.py#L267-L326)
- [coinswitch_mock.py:147-263](file://backend/app/exchanges/coinswitch_mock.py#L147-L263)
- [database.py:23-44](file://backend/app/database.py#L23-L44)
- [state.py:128-142](file://backend/app/bot/state.py#L128-L142)
- [telegram.py:58-113](file://backend/app/notifications/telegram.py#L58-L113)

## Detailed Component Analysis

### ArbitrageStrategy
Responsibilities:
- Symbol discovery across exchanges.
- Price comparison and opportunity scoring.
- Risk validation and funding gating.
- Simultaneous order execution with exception handling and partial-fill mitigation.
- Exit execution, PnL calculation, and trade persistence.

Key behaviors:
- Common symbol discovery: Intersects supported symbols from both exchanges.
- Opportunity scanning: Compares prices, validates via RiskManager, checks funding window, sorts by differential.
- Entry execution: Determines sides, executes orders concurrently, handles failures and partial fills, persists entry, and tracks active trades.
- Exit execution: Closes positions concurrently, computes PnL, updates database, removes from active trades.
- PnL calculation: Net profit equals gross PnL plus estimated funding minus fees.

```mermaid
classDiagram
class ArbitrageStrategy {
-delta : BaseExchange
-coinswitch : BaseExchange
-funding_monitor : FundingMonitor
-risk_manager : RiskManager
-_active_trades : Dict~str, dict~
+get_common_symbols() list
+scan_opportunities() list
+execute_entry(symbol, params) dict?
+execute_exit(symbol) dict?
-_calculate_pnl(entry, exit_info) dict
-_save_trade_entry(trade_info) void
-_update_trade_exit(symbol, exit_info, pnl) void
+get_active_trades() Dict~str, dict~
+has_active_trade(symbol) bool
}
class FundingMonitor {
+should_enter(symbol) Tuple~bool,str~
+should_exit(symbol) Tuple~bool,str~
+get_next_funding_time(symbol) datetime?
}
class RiskManager {
+validate_trade(symbol, delta_price, cs_price) Tuple~bool,str,dict~
+emergency_close_all() Tuple~bool,str~
+handle_partial_fill(exchange, symbol, filled_qty, requested_qty) Tuple~bool,str~
}
class BaseExchange {
<<abstract>>
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_supported_symbols() str[]
+get_price(symbol) float
+get_open_positions() Position[]
}
ArbitrageStrategy --> FundingMonitor : "uses"
ArbitrageStrategy --> RiskManager : "uses"
ArbitrageStrategy --> BaseExchange : "uses"
```

**Diagram sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)

**Section sources**
- [arbitrage.py:44-342](file://backend/app/strategy/arbitrage.py#L44-L342)

### RiskManager
Responsibilities:
- Connectivity checks for both exchanges.
- Price difference validation against threshold.
- Position sizing: desired notional and leverage selection.
- Balance verification and notional matching.
- Partial fill handling and emergency closure.

Validation pipeline:
- Connectivity check.
- Price difference threshold evaluation.
- Position size calculation using portfolio value and capital ratio.
- Balance sufficiency check.
- Quantity derivation and notional matching within tolerance.
- Direction determination based on price comparison.

```mermaid
flowchart TD
Start([Validate Trade]) --> Conn["Check connectivity"]
Conn --> ConnOK{"Connected?"}
ConnOK --> |No| FailConn["Return invalid + reason"]
ConnOK --> |Yes| PriceDiff["Compute price difference %"]
PriceDiff --> PassDiff{"Meets threshold?"}
PassDiff --> |No| FailDiff["Return invalid + reason"]
PassDiff --> |Yes| Size["Calculate notional & leverage"]
Size --> Bal["Check balances vs required margin"]
Bal --> BalOK{"Sufficient?"}
BalOK --> |No| FailBal["Return invalid + reason"]
BalOK --> |Yes| Qty["Compute quantities per exchange"]
Qty --> NotionalMatch["Check notional matching"]
NotionalMatch --> MatchOK{"Within tolerance?"}
MatchOK --> |No| FailMatch["Return invalid + reason"]
MatchOK --> Params["Assemble trade params"]
Params --> Done([Return valid + params])
```

**Diagram sources**
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)

**Section sources**
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)

### FundingMonitor
Responsibilities:
- Determine next funding time across exchanges.
- Define entry window (before funding) and exit window (after funding).
- Enforce minimum time buffer for safe order execution.
- Provide gating decisions for entering and exiting.

```mermaid
flowchart TD
EnterCheck["should_enter(symbol)"] --> InWin["is_entry_window(symbol)"]
InWin --> InWinOK{"In window?"}
InWinOK --> |No| NotYet["Too early/late"]
InWinOK --> |Yes| TimeOK["has_sufficient_entry_time(symbol)"]
TimeOK --> TimeOK{">= 2 min?"}
TimeOK --> |No| NoTime["Insufficient time"]
TimeOK --> |Yes| OKEnter["Should enter"]
ExitCheck["should_exit(symbol)"] --> ExitWin["is_exit_window(symbol)"]
ExitWin --> ExitWinOK{"In window?"}
ExitWinOK --> |No| NotNow["Not in exit window"]
ExitWinOK --> |Yes| OKExit["Should exit"]
```

**Diagram sources**
- [funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)

**Section sources**
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)

### Exchange Adapters
- BaseExchange: Defines the unified interface for price retrieval, order placement, position management, and funding metadata.
- DeltaExchange: Implements REST API calls with HMAC authentication, leverage setting, and IOC market orders.
- CoinSwitchMock: Simulates exchange behavior for development/testing, including randomized price offsets and instant fills with slippage.

```mermaid
classDiagram
class BaseExchange {
<<abstract>>
+connect() bool
+get_balance() Dict~str,float~
+get_price(symbol) float
+get_all_prices() Dict~str,float~
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() str[]
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() Position[]
+set_leverage(symbol, leverage) bool
}
class DeltaExchange {
+connect() bool
+get_balance() Dict~str,float~
+get_price(symbol) float
+get_all_prices() Dict~str,float~
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() str[]
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() Position[]
+set_leverage(symbol, leverage) bool
}
class CoinSwitchMock {
+connect() bool
+get_balance() Dict~str,float~
+get_price(symbol) float
+get_all_prices() Dict~str,float~
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() str[]
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() Position[]
+set_leverage(symbol, leverage) bool
}
DeltaExchange --|> BaseExchange
CoinSwitchMock --|> BaseExchange
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

### Database Integration and PnL Calculation
- Models: Trade stores entry/exit prices, quantities, leverage, notional, direction, PnL breakdown, and status.
- Sessions: AsyncSessionLocal provides async transactions for persistence.
- Entry persistence: Save new trade with OPEN status and basic details.
- Exit persistence: Update exit fields, compute PnL, and set status to CLOSED.
- PnL methodology: Gross PnL from both legs plus estimated funding minus fees.

```mermaid
erDiagram
TRADE {
int id PK
string coin
timestamp entry_time
timestamp exit_time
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
```

**Diagram sources**
- [models.py:19-73](file://backend/app/models.py#L19-L73)

**Section sources**
- [arbitrage.py:246-333](file://backend/app/strategy/arbitrage.py#L246-L333)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [database.py:15-45](file://backend/app/database.py#L15-L45)

### Bot Engine and Runtime
- Main loop: Periodic scanning, portfolio updates, exit checks, entry checks, state broadcasting, and error handling.
- State management: Centralized runtime state, active trades, completed trades, and WebSocket subscriptions.
- Notifications: TelegramNotifier sends trade events and summaries.
- Controls: API endpoints to start, pause, resume, stop, and emergency close.

```mermaid
sequenceDiagram
participant Engine as "BotEngine"
participant Strat as "ArbitrageStrategy"
participant State as "BotState"
participant Notif as "TelegramNotifier"
participant WS as "WebSocket Clients"
Engine->>State : update_portfolio()
Engine->>Strat : get_active_trades()
Engine->>Strat : execute_exit(symbol) if should_exit
Strat-->>Engine : exit_info
Engine->>State : remove_active_trade(symbol)
Engine->>Notif : send_trade_closed()
Engine->>WS : broadcast state updates
Engine->>Strat : scan_opportunities()
Strat-->>Engine : opportunities
Engine->>Strat : execute_entry(symbol, params) if should_enter
Strat-->>Engine : trade_info
Engine->>State : set_active_trade(symbol, info)
Engine->>Notif : send_trade_opened()
Engine->>WS : broadcast state updates
```

**Diagram sources**
- [engine.py:122-299](file://backend/app/bot/engine.py#L122-L299)
- [state.py:128-203](file://backend/app/bot/state.py#L128-L203)
- [telegram.py:58-113](file://backend/app/notifications/telegram.py#L58-L113)

**Section sources**
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

## Dependency Analysis
- Coupling: ArbitrageStrategy depends on RiskManager and FundingMonitor for validation and timing; uses exchange adapters for market data and order execution.
- Cohesion: Each component encapsulates a single responsibility (scanning, risk, funding, persistence).
- External dependencies: httpx for REST calls, SQLAlchemy for async ORM, FastAPI for API, and Telegram Bot API for notifications.
- Circular dependencies: None observed among core components.

```mermaid
graph LR
AS["ArbitrageStrategy"] --> RM["RiskManager"]
AS --> FM["FundingMonitor"]
AS --> EX1["DeltaExchange"]
AS --> EX2["CoinSwitchMock"]
AS --> DB["AsyncSessionLocal"]
BEng["BotEngine"] --> AS
BEng --> TN["TelegramNotifier"]
BEng --> BS["BotState"]
APIR["Routes"] --> BEng
```

**Diagram sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)

**Section sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)

## Performance Considerations
- Concurrency: Simultaneous order execution via concurrent calls reduces latency and improves fill probability.
- Asynchronous I/O: All exchange calls and database operations are async to maximize throughput.
- Batch operations: Grouping state broadcasts and notifications minimizes overhead.
- Caching: Exchange adapters cache product IDs and supported symbols to reduce repeated API calls.
- Time windows: FundingMonitor’s entry/exit windows align execution with funding events, reducing basis risk.
- Partial fills: Early detection and closure prevent imbalances and reduce exposure.
- Error backoff: Main loop sleeps after errors to avoid tight retry loops.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Insufficient balance: RiskManager.check_balances returns reasons; adjust capital ratio or leverage.
- Price difference below threshold: Increase threshold or improve price precision.
- Partial fills: RiskManager.handle_partial_fill closes partial positions; verify exchange slippage and order sizes.
- API connectivity failures: RiskManager.check_connectivity logs errors; verify credentials and network.
- Emergency close: BotEngine.emergency_close triggers RiskManager.emergency_close_all and clears active trades.
- Database errors: _save_trade_entry/_update_trade_exit log exceptions; ensure DATABASE_URL is reachable.

**Section sources**
- [risk_manager.py:33-49](file://backend/app/strategy/risk_manager.py#L33-L49)
- [risk_manager.py:51-70](file://backend/app/strategy/risk_manager.py#L51-L70)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)
- [engine.py:104-120](file://backend/app/bot/engine.py#L104-L120)
- [arbitrage.py:288-333](file://backend/app/strategy/arbitrage.py#L288-L333)

## Conclusion
The ArbitrageStrategy component integrates risk management, funding timing, and simultaneous order execution to capture cross-exchange price discrepancies efficiently. Its modular design enables clear separation of concerns, robust error handling, and scalable persistence and notifications. By tuning configuration parameters and leveraging asynchronous primitives, the system achieves reliable operation across real and simulated exchanges.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Strategy Parameters and Configuration Options
- Price difference threshold: Minimum percentage difference to qualify an opportunity.
- Capital ratio: Fraction of portfolio allocated per trade.
- Funding windows: Entry and exit minutes around funding events.
- Database URL: Async SQLAlchemy connection string for persistence.

**Section sources**
- [config.py:28-32](file://backend/app/config.py#L28-L32)
- [config.py:25-27](file://backend/app/config.py#L25-L27)

### Example Workflows
- Opportunity identification: Scan common symbols, compare prices, validate via RiskManager, gate via FundingMonitor, sort by differential.
- Entry execution: Determine sides, execute orders concurrently, handle exceptions and partial fills, persist entry, notify.
- Exit execution: Check exit window, close positions concurrently, compute PnL, update database, notify.

**Section sources**
- [arbitrage.py:52-188](file://backend/app/strategy/arbitrage.py#L52-L188)
- [engine.py:192-267](file://backend/app/bot/engine.py#L192-L267)