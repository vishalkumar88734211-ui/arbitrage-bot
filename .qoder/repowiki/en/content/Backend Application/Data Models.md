# Data Models

<cite>
**Referenced Files in This Document**
- [models.py](file://backend/app/models.py)
- [database.py](file://backend/app/database.py)
- [schemas.py](file://backend/app/schemas.py)
- [config.py](file://backend/app/config.py)
- [routes.py](file://backend/app/api/routes.py)
- [engine.py](file://backend/app/bot/engine.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [state.py](file://backend/app/bot/state.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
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
This document provides comprehensive data model documentation for the SQLAlchemy ORM implementation used by the Crypto Arbitrage Bot. It covers the trade data schema, portfolio tracking models, and daily summary structures. It also documents entity relationships, field definitions, data types, validation rules, primary/foreign key relationships, indexing strategies, query optimization patterns, Pydantic schemas for API serialization and validation, database migration patterns, data lifecycle management, and performance considerations. Finally, it includes examples of common queries and integration with trading algorithms.

## Project Structure
The data model layer is organized around three primary areas:
- SQLAlchemy ORM models for persistence
- Async database setup and session management
- Pydantic schemas for API serialization and validation

```mermaid
graph TB
subgraph "Data Layer"
M["models.py<br/>ORM Models"]
D["database.py<br/>Async Engine & Session"]
S["schemas.py<br/>Pydantic Schemas"]
end
subgraph "API Layer"
R["routes.py<br/>REST Endpoints"]
end
subgraph "Bot Core"
E["engine.py<br/>Bot Engine"]
A["arbitrage.py<br/>Arbitrage Strategy"]
F["funding_monitor.py<br/>Funding Windows"]
ST["state.py<br/>Runtime State"]
end
subgraph "Exchanges"
B["base.py<br/>Exchange Interface"]
DX["delta_exchange.py<br/>Delta Exchange Adapter"]
CX["coinswitch_mock.py<br/>CoinSwitch Mock"]
end
M --> D
R --> M
R --> S
E --> A
E --> F
E --> ST
A --> M
A --> D
A --> B
B --> DX
B --> CX
```

**Diagram sources**
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [delta_exchange.py:1-358](file://backend/app/exchanges/delta_exchange.py#L1-L358)
- [coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)

**Section sources**
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [delta_exchange.py:1-358](file://backend/app/exchanges/delta_exchange.py#L1-L358)
- [coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)

## Core Components
This section documents the core data entities and their relationships, focusing on the trade record model and daily summary model.

- Trade Model
  - Purpose: Persist completed or in-progress arbitrage trades with entry/exit prices, quantities, leverage, notional value, direction, funding received, fees paid, net profit, and status.
  - Key Fields:
    - id: integer, primary key, autoincrement
    - coin: string, indexed for efficient filtering by trading pair
    - entry_time: datetime with timezone, server default to current time
    - exit_time: datetime with timezone, nullable
    - delta_entry_price, coinswitch_entry_price: floats
    - delta_exit_price, coinswitch_exit_price: floats, nullable
    - quantity, leverage, notional_value: floats/integers
    - direction: string indicating long/short allocation across exchanges
    - funding_received, fees_paid, net_profit: floats
    - status: enum TradeStatus with values open, closed, partial, cancelled, failed
  - Indexing: coin is indexed to optimize queries by trading pair.
  - Validation Rules:
    - Non-negative numeric fields for pricing and quantities.
    - Status constrained to predefined enum values.
    - exit_time and exit prices are null until trade closes.
  - Relationships: No foreign keys; each trade is an independent record.

- DailySummary Model
  - Purpose: Store aggregated daily profit/loss metrics.
  - Key Fields:
    - id: integer, primary key, autoincrement
    - date: string, unique constraint, represents YYYY-MM-DD
    - total_trades, winning_trades, losing_trades: integers
    - total_profit, total_fees, total_funding: floats
  - Indexing: Unique index on date ensures single summary per day.
  - Validation Rules:
    - date must be unique and formatted as string.
    - Aggregates default to zero and are updated during bot lifecycle.

- TradeStatus Enum
  - Values: open, closed, partial, cancelled, failed.
  - Used to track lifecycle of a trade record.

- Entity Relationships
  - There are no explicit foreign keys between Trade and DailySummary.
  - Trades are linked to DailySummary via date extraction from timestamps during aggregation.

**Section sources**
- [models.py:10-17](file://backend/app/models.py#L10-L17)
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [models.py:61-73](file://backend/app/models.py#L61-L73)

## Architecture Overview
The data model architecture integrates asynchronous SQLAlchemy ORM with FastAPI endpoints and the bot engine. The bot engine executes strategies, persists trade entries, and updates trade exits. API routes expose trade history and portfolio snapshots, serializing data via Pydantic schemas.

```mermaid
classDiagram
class Trade {
+int id
+string coin
+datetime entry_time
+datetime exit_time
+float delta_entry_price
+float coinswitch_entry_price
+float delta_exit_price
+float coinswitch_exit_price
+float quantity
+int leverage
+float notional_value
+string direction
+float funding_received
+float fees_paid
+float net_profit
+TradeStatus status
}
class DailySummary {
+int id
+string date
+int total_trades
+int winning_trades
+int losing_trades
+float total_profit
+float total_fees
+float total_funding
}
class TradeStatus {
<<enum>>
+OPEN
+CLOSED
+PARTIAL
+CANCELLED
+FAILED
}
Trade --> TradeStatus : "uses"
```

**Diagram sources**
- [models.py:10-17](file://backend/app/models.py#L10-L17)
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [models.py:61-73](file://backend/app/models.py#L61-L73)

**Section sources**
- [models.py:10-17](file://backend/app/models.py#L10-L17)
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [models.py:61-73](file://backend/app/models.py#L61-L73)

## Detailed Component Analysis

### Trade Persistence and Lifecycle
The Trade model is persisted during entry and updated upon exit. The strategy coordinates order placement and PnL calculation, then persists or updates records asynchronously.

```mermaid
sequenceDiagram
participant Strat as "ArbitrageStrategy"
participant DB as "AsyncSession"
participant ORM as "Trade Model"
Strat->>Strat : "execute_entry(symbol, params)"
Strat->>DB : "AsyncSessionLocal()"
DB->>ORM : "INSERT Trade (OPEN)"
ORM-->>DB : "commit()"
Strat-->>Strat : "store in active_trades"
Strat->>Strat : "execute_exit(symbol)"
Strat->>DB : "AsyncSessionLocal()"
DB->>ORM : "UPDATE Trade (CLOSED, exit_time, prices, PnL)"
ORM-->>DB : "commit()"
Strat-->>Strat : "remove from active_trades"
```

**Diagram sources**
- [arbitrage.py:288-307](file://backend/app/strategy/arbitrage.py#L288-L307)
- [arbitrage.py:308-333](file://backend/app/strategy/arbitrage.py#L308-L333)
- [database.py:23-27](file://backend/app/database.py#L23-L27)

**Section sources**
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [arbitrage.py:288-333](file://backend/app/strategy/arbitrage.py#L288-L333)
- [database.py:23-27](file://backend/app/database.py#L23-L27)

### API Exposure and Serialization
The REST API exposes trade history and portfolio snapshots. Responses are serialized using Pydantic schemas.

```mermaid
sequenceDiagram
participant Client as "Dashboard/Frontend"
participant API as "FastAPI Routes"
participant DB as "AsyncSession"
participant ORM as "Trade Model"
participant PY as "Pydantic Schemas"
Client->>API : "GET /api/trades?limit=N"
API->>DB : "select(Trade).where(status=CLOSED).order_by(exit_time).limit(N)"
DB->>ORM : "execute()"
ORM-->>DB : "scalars().all()"
DB-->>API : "Trade instances"
API->>PY : "TradeResponse.model_validate(trade) for each"
PY-->>API : "Serialized JSON"
API-->>Client : "List[TradeResponse]"
```

**Diagram sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [schemas.py:18-39](file://backend/app/schemas.py#L18-L39)
- [models.py:19-58](file://backend/app/models.py#L19-L58)

**Section sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [schemas.py:18-39](file://backend/app/schemas.py#L18-L39)
- [models.py:19-58](file://backend/app/models.py#L19-L58)

### Portfolio Tracking and Runtime State
Portfolio snapshots are computed by the bot engine and exposed via API. The runtime state maintains active trades and completed trade history.

```mermaid
flowchart TD
Start(["Update Portfolio"]) --> FetchBal["Fetch balances from exchanges"]
FetchBal --> Unrealized["Compute unrealized PnL from open positions"]
Unrealized --> Calc["Aggregate delta + coinswitch balances"]
Calc --> UpdateState["Update bot_state.portfolio"]
UpdateState --> Serialize["Serialize via PortfolioResponse"]
Serialize --> End(["Expose via GET /api/portfolio"])
```

**Diagram sources**
- [engine.py:165-191](file://backend/app/bot/engine.py#L165-L191)
- [state.py:114-127](file://backend/app/bot/state.py#L114-L127)
- [schemas.py:9-16](file://backend/app/schemas.py#L9-L16)

**Section sources**
- [engine.py:165-191](file://backend/app/bot/engine.py#L165-L191)
- [state.py:114-127](file://backend/app/bot/state.py#L114-L127)
- [schemas.py:9-16](file://backend/app/schemas.py#L9-L16)

### Funding Windows and Entry/Exit Timing
Funding windows determine optimal entry and exit timing. The funding monitor calculates entry and exit windows relative to funding settlement times.

```mermaid
flowchart TD
A["Get next funding time (sooner of two exchanges)"] --> B["Compute seconds until funding"]
B --> C{"Within entry window?"}
C --> |Yes| D["Check sufficient time to execute orders"]
D --> |Yes| E["should_enter = True"]
D --> |No| F["should_enter = False (insufficient time)"]
C --> |No| G["should_enter = False (window passed/early)"]
E --> H["Execute simultaneous entry orders"]
H --> I["Persist Trade (OPEN)"]
I --> J["Update active_trades"]
J --> K["Monitor until exit window"]
K --> L{"Within exit window?"}
L --> |Yes| M["Execute simultaneous exit orders"]
M --> N["Update Trade (CLOSED) with PnL"]
N --> O["Update daily profit"]
O --> P["Notify and broadcast state"]
```

**Diagram sources**
- [funding_monitor.py:38-142](file://backend/app/strategy/funding_monitor.py#L38-L142)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [engine.py:229-267](file://backend/app/bot/engine.py#L229-L267)

**Section sources**
- [funding_monitor.py:38-142](file://backend/app/strategy/funding_monitor.py#L38-L142)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [engine.py:229-267](file://backend/app/bot/engine.py#L229-L267)

### Exchange Abstractions and Data Flow
The exchange layer defines a common interface and provides concrete implementations for Delta Exchange and a CoinSwitch mock. These adapters supply market data, funding times, and order execution results used by the strategy.

```mermaid
classDiagram
class BaseExchange {
<<abstract>>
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
+connect()
+get_balance()
+get_price()
+get_all_prices()
+get_funding_rate()
+get_next_funding_time()
+get_max_leverage()
+get_supported_symbols()
+place_order()
+close_position()
+get_open_positions()
+set_leverage()
+close()
}
class CoinSwitchMock {
+connect()
+get_balance()
+get_price()
+get_all_prices()
+get_funding_rate()
+get_next_funding_time()
+get_max_leverage()
+get_supported_symbols()
+place_order()
+close_position()
+get_open_positions()
+set_leverage()
+close()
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
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

## Dependency Analysis
This section maps dependencies among models, database setup, API routes, bot engine, and schemas.

```mermaid
graph LR
CFG["config.py"] --> DB["database.py"]
DB --> MODELS["models.py"]
MODELS --> ROUTES["routes.py"]
ROUTES --> SCHEMAS["schemas.py"]
ENGINE["engine.py"] --> STRAT["arbitrage.py"]
STRAT --> MODELS
STRAT --> DB
ENGINE --> FM["funding_monitor.py"]
ENGINE --> STATE["state.py"]
STRAT --> EXBASE["base.py"]
EXBASE --> DEX["delta_exchange.py"]
EXBASE --> CS["coinswitch_mock.py"]
```

**Diagram sources**
- [config.py:1-45](file://backend/app/config.py#L1-L45)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [delta_exchange.py:1-358](file://backend/app/exchanges/delta_exchange.py#L1-L358)
- [coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)

**Section sources**
- [config.py:1-45](file://backend/app/config.py#L1-L45)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [delta_exchange.py:1-358](file://backend/app/exchanges/delta_exchange.py#L1-L358)
- [coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)

## Performance Considerations
- Asynchronous ORM: The application uses async SQLAlchemy sessions to avoid blocking I/O and improve throughput under concurrent load.
- Indexing: The coin column in the Trade model is indexed to accelerate queries filtering by trading pair.
- Query Patterns:
  - Favor filtered queries with ordering and limits for trade history.
  - Use scalar loading for lightweight projections.
- Connection Management: AsyncSessionLocal is configured with expire_on_commit disabled to reduce overhead.
- Data Volume: The runtime state maintains a capped history of completed trades to limit memory footprint.
- Timezone Handling: Timestamps include timezone awareness to prevent ambiguous comparisons across timezones.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Database Initialization
  - Ensure the database URL is correctly configured and the database file location is writable.
  - Verify that tables are created on startup via the initialization routine.
- Session Management
  - Sessions commit on success and roll back on exceptions; errors surface to callers for handling.
- Trade Persistence Failures
  - Entry and exit persistence occur within try/except blocks; failures are logged and do not crash the loop.
- Funding Window Checks
  - If entry/exit checks fail, review funding times returned by exchanges and ensure sufficient time margins.
- API Serialization
  - Pydantic schemas enforce strict typing; mismatches will raise validation errors.

**Section sources**
- [database.py:30-44](file://backend/app/database.py#L30-L44)
- [arbitrage.py:288-333](file://backend/app/strategy/arbitrage.py#L288-L333)
- [funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)

## Conclusion
The data model layer combines asynchronous SQLAlchemy ORM with robust Pydantic schemas to support a high-frequency arbitrage bot. The Trade and DailySummary models capture lifecycle events and daily aggregates, while the bot engine and strategy coordinate entry/exit timing based on funding windows. The API layer exposes portfolio snapshots and trade history with validated serialization. Proper indexing, async session management, and disciplined error handling ensure reliable operation under real-time trading conditions.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Configuration and Environment
- Database URL defaults to a local SQLite file; adjust for production deployments.
- Trading parameters such as thresholds and windows are configurable via environment settings.

**Section sources**
- [config.py:25-32](file://backend/app/config.py#L25-L32)
- [main.py:28-50](file://backend/app/main.py#L28-L50)

### Appendix B: Example Queries and Access Patterns
- Retrieve last N closed trades ordered by exit time:
  - SQL-like pattern: select Trade where status equals closed, order by exit_time descending, limit N.
  - Implementation reference: [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- Insert a new trade entry:
  - Instantiate Trade with OPEN status and commit session.
  - Implementation reference: [arbitrage.py:288-307](file://backend/app/strategy/arbitrage.py#L288-L307)
- Update a trade with exit data and PnL:
  - Select latest OPEN trade by coin and entry_time, update fields, set status to CLOSED.
  - Implementation reference: [arbitrage.py:308-333](file://backend/app/strategy/arbitrage.py#L308-L333)

**Section sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [arbitrage.py:288-307](file://backend/app/strategy/arbitrage.py#L288-L307)
- [arbitrage.py:308-333](file://backend/app/strategy/arbitrage.py#L308-L333)