# Strategy Components

<cite>
**Referenced Files in This Document**
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [engine.py](file://backend/app/bot/engine.py)
- [state.py](file://backend/app/bot/state.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [routes.py](file://backend/app/api/routes.py)
- [models.py](file://backend/app/models.py)
- [config.py](file://backend/app/config.py)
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
This document explains the modular trading strategy architecture implemented in the arbitrage bot. It focuses on:
- Arbitrage strategy implementation: opportunity detection, simultaneous order execution, and profit calculation
- Funding monitor: time-based entry/exit coordination and window management
- Risk manager: position sizing, safety mechanisms, and partial fill handling
- Strategy parameter configuration, performance optimization, and integration patterns
- Examples of customization and extension possibilities

The system is built around a clean separation of concerns: the Bot Engine coordinates scanning and execution, the Arbitrage Strategy encapsulates trade logic, the Risk Manager enforces safety rules, and the Funding Monitor synchronizes actions with funding events.

## Project Structure
The backend is organized into cohesive modules:
- Strategy: arbitrage.py, funding_monitor.py, risk_manager.py
- Bot: engine.py, state.py
- Exchanges: base.py, delta_exchange.py, coinswitch_mock.py
- API: routes.py
- Persistence: models.py
- Configuration: config.py
- Application entry: main.py

```mermaid
graph TB
subgraph "Bot Layer"
BE["BotEngine<br/>engine.py"]
BS["BotState<br/>state.py"]
end
subgraph "Strategy Layer"
AS["ArbitrageStrategy<br/>arbitrage.py"]
FM["FundingMonitor<br/>funding_monitor.py"]
RM["RiskManager<br/>risk_manager.py"]
end
subgraph "Exchanges Layer"
BX["BaseExchange<br/>base.py"]
DX["DeltaExchange<br/>delta_exchange.py"]
CX["CoinSwitchMock<br/>coinswitch_mock.py"]
end
subgraph "API/Persistence"
API["Routes<br/>routes.py"]
DB["Models<br/>models.py"]
CFG["Config<br/>config.py"]
end
BE --> AS
BE --> FM
BE --> RM
BE --> BS
AS --> FM
AS --> RM
AS --> DX
AS --> CX
RM --> DX
RM --> CX
FM --> DX
FM --> CX
API --> BS
API --> DB
BE --> API
BE --> CFG
```

**Diagram sources**
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [config.py:9-45](file://backend/app/config.py#L9-L45)

**Section sources**
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [config.py:9-45](file://backend/app/config.py#L9-L45)

## Core Components
- ArbitrageStrategy: Orchestrates scanning, entry/exit execution, and PnL calculation. It ensures simultaneous order placement and handles partial fills and emergency closures.
- RiskManager: Validates trades, calculates position sizes, enforces thresholds, and manages emergency close-all scenarios.
- FundingMonitor: Coordinates entry/exit windows around funding events and provides time-to-funding utilities.

Key integration points:
- BotEngine composes and coordinates the three strategy components, manages state, and exposes control endpoints.
- Exchange adapters implement a common BaseExchange interface, enabling pluggable exchange support.

**Section sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)

## Architecture Overview
The system follows a layered architecture:
- Presentation/API: FastAPI routes expose bot controls and live data via WebSocket
- Bot Engine: Main loop that scans, validates, executes, and monitors trades
- Strategy Layer: Risk, funding, and arbitrage logic
- Exchange Adapters: Pluggable implementations of BaseExchange
- Persistence: SQLAlchemy models for trade records

```mermaid
sequenceDiagram
participant FE as "Frontend Dashboard"
participant API as "FastAPI Routes<br/>routes.py"
participant BE as "BotEngine<br/>engine.py"
participant AS as "ArbitrageStrategy<br/>arbitrage.py"
participant RM as "RiskManager<br/>risk_manager.py"
participant FM as "FundingMonitor<br/>funding_monitor.py"
participant DX as "DeltaExchange<br/>delta_exchange.py"
participant CX as "CoinSwitchMock<br/>coinswitch_mock.py"
FE->>API : "Start Bot"
API->>BE : "start()"
BE->>BE : "_main_loop()"
BE->>AS : "scan_opportunities()"
AS->>RM : "validate_trade(symbol, delta_price, cs_price)"
RM-->>AS : "trade_params"
AS->>FM : "should_enter(symbol)"
FM-->>AS : "should_enter"
AS->>DX : "place_order(...)"
AS->>CX : "place_order(...)"
DX-->>AS : "OrderResult"
CX-->>AS : "OrderResult"
AS-->>BE : "trade_info"
BE->>API : "broadcast state"
BE->>FM : "should_exit(symbol)"
FM-->>BE : "should_exit"
BE->>AS : "execute_exit(symbol)"
AS->>DX : "close_position(symbol)"
AS->>CX : "close_position(symbol)"
DX-->>AS : "OrderResult"
CX-->>AS : "OrderResult"
AS-->>BE : "exit_info + PnL"
BE->>API : "broadcast state"
```

**Diagram sources**
- [engine.py:122-293](file://backend/app/bot/engine.py#L122-L293)
- [arbitrage.py:52-244](file://backend/app/strategy/arbitrage.py#L52-L244)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)
- [delta_exchange.py:267-326](file://backend/app/exchanges/delta_exchange.py#L267-L326)
- [coinswitch_mock.py:147-263](file://backend/app/exchanges/coinswitch_mock.py#L147-L263)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

## Detailed Component Analysis

### Arbitrage Strategy
Responsibilities:
- Opportunity detection: scan common symbols, compare prices, validate via RiskManager, confirm funding window
- Simultaneous entry/exit: place/close orders concurrently on both exchanges
- Profit calculation: compute PnL considering spread, funding, and fees
- Persistence: save entries and update exits in the database

Key behaviors:
- Entry execution uses concurrent order placement and robust error handling for partial fills
- Exit execution closes both sides and computes net profit
- Active trades are tracked locally and persisted to the database

```mermaid
flowchart TD
Start(["Entry Execution"]) --> DetermineSides["Determine sides from direction"]
DetermineSides --> PlaceSimultaneous["Place orders on both exchanges concurrently"]
PlaceSimultaneous --> HandleExceptions{"Any exception?"}
HandleExceptions --> |Yes| LogError["Log error and convert to OrderResult"]
HandleExceptions --> |No| ValidateResults{"Both orders success?"}
ValidateResults --> |No| CloseOpposite["Close the failed side position"]
ValidateResults --> |Yes| PartialFillCheck["Check partial fills via RiskManager"]
PartialFillCheck --> PartialOK{"Partial fill OK?"}
PartialOK --> |No| EmergencyClose["Emergency close both sides"]
PartialOK --> |Yes| SaveTrade["Persist trade entry"]
SaveTrade --> TrackActive["Track active trade"]
TrackActive --> End(["Entry Complete"])
```

**Diagram sources**
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

**Section sources**
- [arbitrage.py:52-244](file://backend/app/strategy/arbitrage.py#L52-L244)
- [arbitrage.py:246-286](file://backend/app/strategy/arbitrage.py#L246-L286)
- [arbitrage.py:288-334](file://backend/app/strategy/arbitrage.py#L288-L334)

### Risk Manager
Responsibilities:
- Connectivity checks for both exchanges
- Price difference validation and direction determination
- Position sizing and leverage selection
- Balance verification and notional matching
- Partial fill handling and emergency close-all

Design highlights:
- Uses configuration thresholds for price differences and capital allocation
- Calculates notional and quantities while enforcing strict notional matching tolerance
- Provides emergency close-all across both exchanges

```mermaid
flowchart TD
Start(["validate_trade"]) --> Conn["check_connectivity"]
Conn --> Diff["check_price_difference"]
Diff --> Size["calculate_position_size"]
Size --> Bal["check_balances"]
Bal --> Qty["calculate_quantity for both sides"]
Qty --> Match{"Notional matched within tolerance?"}
Match --> |No| Reject["Reject trade"]
Match --> |Yes| Params["Assemble trade_params"]
Params --> Done(["Return valid trade"])
```

**Diagram sources**
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)

**Section sources**
- [risk_manager.py:33-71](file://backend/app/strategy/risk_manager.py#L33-L71)
- [risk_manager.py:72-97](file://backend/app/strategy/risk_manager.py#L72-L97)
- [risk_manager.py:98-126](file://backend/app/strategy/risk_manager.py#L98-L126)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [risk_manager.py:194-232](file://backend/app/strategy/risk_manager.py#L194-L232)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

### Funding Monitor
Responsibilities:
- Determine next funding time across exchanges and choose the earlier settlement
- Define entry and exit windows around funding
- Provide time-to-funding and time-since-funding helpers
- Gate entry/exit decisions based on window conditions and sufficient execution time

```mermaid
flowchart TD
Start(["should_enter(symbol)"]) --> InWindow["is_entry_window(symbol)"]
InWindow --> |No| NotNow["Return False with reason"]
InWindow --> |Yes| Sufficient["has_sufficient_entry_time(symbol)"]
Sufficient --> |No| NotNow
Sufficient --> |Yes| Ok(["Return True"])
```

**Diagram sources**
- [funding_monitor.py:125-142](file://backend/app/strategy/funding_monitor.py#L125-L142)

**Section sources**
- [funding_monitor.py:38-57](file://backend/app/strategy/funding_monitor.py#L38-L57)
- [funding_monitor.py:59-99](file://backend/app/strategy/funding_monitor.py#L59-L99)
- [funding_monitor.py:101-116](file://backend/app/strategy/funding_monitor.py#L101-L116)
- [funding_monitor.py:117-142](file://backend/app/strategy/funding_monitor.py#L117-L142)
- [funding_monitor.py:144-156](file://backend/app/strategy/funding_monitor.py#L144-L156)

### Bot Engine and State Management
Responsibilities:
- Run the main loop: portfolio updates, exit checks, entry scans, state broadcasting
- Manage bot lifecycle: start, pause, resume, stop, emergency close
- Integrate with WebSocket and API for real-time dashboards
- Track daily profit and maintain active/completed trade histories

```mermaid
classDiagram
class BotEngine {
+start()
+pause()
+resume()
+stop()
+emergency_close()
-_main_loop()
-_check_entries()
-_check_exits()
-_broadcast_state()
-_update_portfolio()
}
class BotState {
+start()
+pause()
+resume()
+stop()
+update_portfolio(...)
+set_active_trade(...)
+remove_active_trade(...)
+add_completed_trade(...)
+subscribe_ws()
+unsubscribe_ws(...)
+broadcast_ws(...)
}
BotEngine --> BotState : "updates and reads"
```

**Diagram sources**
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)

**Section sources**
- [engine.py:65-121](file://backend/app/bot/engine.py#L65-L121)
- [engine.py:122-293](file://backend/app/bot/engine.py#L122-L293)
- [state.py:85-106](file://backend/app/bot/state.py#L85-L106)
- [state.py:128-142](file://backend/app/bot/state.py#L128-L142)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)

### Exchange Abstractions and Implementations
- BaseExchange defines the interface for connectivity, pricing, funding, leverage, order placement, position management, and open positions
- DeltaExchange implements authenticated REST calls with HMAC signing and IOC market orders
- CoinSwitchMock simulates exchange behavior for development and testing with randomized offsets and slippage

```mermaid
classDiagram
class BaseExchange {
<<abstract>>
+connect() bool
+get_balance() Dict
+get_price(symbol) float
+get_all_prices() Dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() List
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() Position[]
+set_leverage(symbol, leverage) bool
}
class DeltaExchange {
+connect() bool
+get_balance() Dict
+get_price(symbol) float
+get_all_prices() Dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() List
+place_order(...) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() Position[]
+set_leverage(symbol, leverage) bool
}
class CoinSwitchMock {
+connect() bool
+get_balance() Dict
+get_price(symbol) float
+get_all_prices() Dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() List
+place_order(...) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() Position[]
+set_leverage(symbol, leverage) bool
}
BaseExchange <|-- DeltaExchange
BaseExchange <|-- CoinSwitchMock
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:101-136](file://backend/app/exchanges/delta_exchange.py#L101-L136)
- [delta_exchange.py:138-201](file://backend/app/exchanges/delta_exchange.py#L138-L201)
- [delta_exchange.py:267-326](file://backend/app/exchanges/delta_exchange.py#L267-L326)
- [coinswitch_mock.py:77-92](file://backend/app/exchanges/coinswitch_mock.py#L77-L92)
- [coinswitch_mock.py:94-133](file://backend/app/exchanges/coinswitch_mock.py#L94-L133)
- [coinswitch_mock.py:147-263](file://backend/app/exchanges/coinswitch_mock.py#L147-L263)

### API and Persistence
- Routes expose portfolio, running trades, trade history, and bot controls
- WebSocket streams live updates to the dashboard
- Models define trade records and daily summaries

```mermaid
graph LR
API["routes.py"] --> State["state.py"]
API --> DB["models.py"]
API --> Engine["engine.py"]
State --> WS["WebSocket"]
Engine --> State
Engine --> API
```

**Diagram sources**
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [engine.py:268-293](file://backend/app/bot/engine.py#L268-L293)

**Section sources**
- [routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

## Dependency Analysis
- Coupling: BotEngine depends on Strategy components and state; Strategy components depend on exchange adapters and configuration
- Cohesion: Each module encapsulates a distinct concern (execution, risk, funding, state)
- External dependencies: httpx for DeltaExchange, SQLAlchemy for persistence, FastAPI for API

```mermaid
graph TB
BE["BotEngine"] --> AS["ArbitrageStrategy"]
BE --> RM["RiskManager"]
BE --> FM["FundingMonitor"]
AS --> RM
AS --> FM
AS --> DX["DeltaExchange"]
AS --> CX["CoinSwitchMock"]
RM --> DX
RM --> CX
FM --> DX
FM --> CX
BE --> API["routes.py"]
API --> State["state.py"]
API --> DB["models.py"]
```

**Diagram sources**
- [engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)
- [arbitrage.py:31-42](file://backend/app/strategy/arbitrage.py#L31-L42)
- [risk_manager.py:27-29](file://backend/app/strategy/risk_manager.py#L27-L29)
- [funding_monitor.py:25-36](file://backend/app/strategy/funding_monitor.py#L25-L36)

**Section sources**
- [engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)
- [arbitrage.py:31-42](file://backend/app/strategy/arbitrage.py#L31-L42)
- [risk_manager.py:27-29](file://backend/app/strategy/risk_manager.py#L27-L29)
- [funding_monitor.py:25-36](file://backend/app/strategy/funding_monitor.py#L25-L36)

## Performance Considerations
- Concurrency: Simultaneous order placement reduces latency risk and improves execution reliability
- Asynchronous I/O: Exchange adapters and database operations use async to minimize blocking
- Window gating: FundingMonitor prevents premature or rushed executions near funding events
- Batch operations: Portfolio snapshots and state broadcasts reduce repeated computations
- Logging and error backoff: Controlled retries and notifications prevent cascading failures

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Connectivity failures: RiskManager’s connectivity checks surface exchange errors; verify API keys and network
- Insufficient balance: RiskManager enforces required margins; adjust capital ratio or leverage
- Partial fills: RiskManager’s partial-fill handling closes imbalanced positions; review slippage and order sizes
- Entry/exit timing: FundingMonitor gates operations; ensure sufficient time before/after funding
- Database errors: Trade persistence uses async sessions; check connection string and migrations

**Section sources**
- [risk_manager.py:33-49](file://backend/app/strategy/risk_manager.py#L33-L49)
- [risk_manager.py:51-71](file://backend/app/strategy/risk_manager.py#L51-L71)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)
- [funding_monitor.py:117-142](file://backend/app/strategy/funding_monitor.py#L117-L142)
- [arbitrage.py:288-334](file://backend/app/strategy/arbitrage.py#L288-L334)

## Conclusion
The strategy components form a robust, modular framework for funding arbitrage:
- ArbitrageStrategy centralizes trade orchestration and PnL accounting
- RiskManager enforces safety and sizing policies
- FundingMonitor aligns operations with funding events
- BotEngine integrates all pieces and exposes a dashboard-friendly API

This design enables straightforward customization and extension, such as adding new exchanges, adjusting risk rules, or expanding funding window logic.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Strategy Parameter Configuration
Key parameters controlling behavior:
- Price difference threshold: minimum percentage difference to qualify an opportunity
- Capital ratio: fraction of portfolio allocated per trade
- Funding entry/exit windows: minutes before/after funding for coordinated actions

These are loaded from environment variables and validated at startup.

**Section sources**
- [config.py:28-32](file://backend/app/config.py#L28-L32)
- [engine.py:40-45](file://backend/app/bot/engine.py#L40-L45)

### Integration Patterns
- Dependency injection: BotEngine constructs strategy components with exchange instances and configuration
- Event-driven state: BotState acts as a central hub for runtime data and WebSocket broadcasts
- Pluggable exchanges: BaseExchange allows swapping implementations (e.g., real vs. mock)
- API-first: Routes expose controls and data; WebSocket pushes updates to the dashboard

**Section sources**
- [engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

### Customization and Extension Examples
- Add a new exchange: Implement BaseExchange, integrate into BotEngine, and wire into RiskManager/FundingMonitor
- Adjust risk rules: Modify validate_trade logic or introduce new thresholds
- Expand funding logic: Extend FundingMonitor to consider multiple funding events or external signals
- Enhance PnL modeling: Incorporate funding received and realized PnL from exchange data

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [funding_monitor.py:14-23](file://backend/app/strategy/funding_monitor.py#L14-L23)
- [arbitrage.py:246-286](file://backend/app/strategy/arbitrage.py#L246-L286)