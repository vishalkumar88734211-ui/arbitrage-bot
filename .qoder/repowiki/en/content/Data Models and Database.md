# Data Models and Database

<cite>
**Referenced Files in This Document**
- [models.py](file://backend/app/models.py)
- [schemas.py](file://backend/app/schemas.py)
- [database.py](file://backend/app/database.py)
- [config.py](file://backend/app/config.py)
- [routes.py](file://backend/app/api/routes.py)
- [main.py](file://backend/app/main.py)
- [state.py](file://backend/app/bot/state.py)
- [engine.py](file://backend/app/bot/engine.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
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
This document provides comprehensive data model documentation for the arbitrage bot’s persistence layer. It covers the trade data schema, ORM configuration, database operations, entity relationships, field definitions, data types, indexes, constraints, validation rules, business rules enforcement, data lifecycle management, query patterns, caching strategies, performance considerations, and migration strategies. It also includes schema diagrams, sample data examples, and practical guidance for data retention, backups, and evolution.

## Project Structure
The data persistence layer centers around SQLAlchemy declarative models, an async engine/session factory, and FastAPI endpoints that expose trade and portfolio data. Runtime state is maintained in-memory and periodically persisted to the database during trade lifecycle events.

```mermaid
graph TB
subgraph "Application"
CFG["Config (settings)"]
DB["Database (SQLite via aiosqlite)"]
ORM["SQLAlchemy ORM Models"]
API["FastAPI Routes"]
STATE["Bot State (in-memory)"]
ENGINE["Bot Engine"]
end
CFG --> DB
ORM --> DB
API --> ORM
ENGINE --> ORM
ENGINE --> STATE
API --> STATE
```

**Diagram sources**
- [config.py:25-26](file://backend/app/config.py#L25-L26)
- [database.py:16-27](file://backend/app/database.py#L16-L27)
- [models.py:19-72](file://backend/app/models.py#L19-L72)
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [state.py:46-207](file://backend/app/bot/state.py#L46-L207)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)

**Section sources**
- [main.py:34-39](file://backend/app/main.py#L34-L39)
- [database.py:30-44](file://backend/app/database.py#L30-L44)

## Core Components
- Trade model: Represents individual arbitrage trades with entry/exit prices, timestamps, quantities, leverage, direction, funding received, fees paid, net profit, and status.
- DailySummary model: Aggregates daily profit/loss metrics including total trades, winning/losing counts, total profit/loss, total fees, and total funding.
- Pydantic schemas: Define API request/response shapes for portfolio, trade, running trade, bot status, and WebSocket messages.
- Async SQLAlchemy setup: Provides an async engine and session factory backed by SQLite.
- Bot state: Maintains runtime portfolio snapshots, active trades, and completed trades history; integrates with API and WebSocket endpoints.

Key implementation references:
- Trade model definition and fields: [models.py:19-58](file://backend/app/models.py#L19-L58)
- DailySummary model definition: [models.py:61-72](file://backend/app/models.py#L61-L72)
- Pydantic schemas: [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- Async engine and session factory: [database.py:16-27](file://backend/app/database.py#L16-L27)
- Database initialization: [database.py:30-33](file://backend/app/database.py#L30-L33)
- Bot state data structures: [state.py:23-44](file://backend/app/bot/state.py#L23-L44)

**Section sources**
- [models.py:19-72](file://backend/app/models.py#L19-L72)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- [database.py:16-33](file://backend/app/database.py#L16-L33)
- [state.py:23-44](file://backend/app/bot/state.py#L23-L44)

## Architecture Overview
The system persists completed trades and maintains daily summaries. Completed trades are recorded in the trades table upon exit, and daily summaries are computed and emitted by the bot engine. The API exposes historical trade data and real-time state via WebSocket.

```mermaid
sequenceDiagram
participant API as "FastAPI Routes"
participant DB as "SQLAlchemy ORM"
participant ENG as "Bot Engine"
participant ST as "Bot State"
API->>DB : Query last N closed trades
DB-->>API : Trade records
ENG->>ST : Update completed trades
ENG->>DB : Persist trade on exit
DB-->>ENG : Acknowledge write
API->>ST : Read active trades/portfolio
ST-->>API : Live data
```

**Diagram sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [engine.py:249-257](file://backend/app/bot/engine.py#L249-L257)
- [state.py:136-141](file://backend/app/bot/state.py#L136-L141)

## Detailed Component Analysis

### Trade Model
Represents a single arbitrage trade with lifecycle and financial details.

Fields and types:
- id: integer, primary key, autoincrement
- coin: string (index enabled)
- entry_time: datetime with timezone, server default now
- exit_time: datetime with timezone (nullable)
- delta_entry_price: float
- coinswitch_entry_price: float
- delta_exit_price: float (nullable)
- coinswitch_exit_price: float (nullable)
- quantity: float
- leverage: integer
- notional_value: float
- direction: string
- funding_received: float (default 0)
- fees_paid: float (default 0)
- net_profit: float (default 0)
- status: enum TradeStatus (open, closed, partial, cancelled, failed)

Constraints and indexes:
- Primary key on id
- Index on coin for frequent filtering by asset
- Unique constraints: none declared at model level
- Default values applied for numeric fields

Validation and business rules:
- Status transitions enforced by bot engine; closed trades are persisted with exit_time and net_profit populated
- Direction encodes the strategy (e.g., long/short on exchanges)
- Notional value and leverage derive capital allocation per configuration

Lifecycle management:
- Created when entry executes
- Updated on exit with exit_time, exit prices, and net_profit
- Persisted to trades table upon closure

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
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [models.py:10-16](file://backend/app/models.py#L10-L16)

**Section sources**
- [models.py:19-58](file://backend/app/models.py#L19-L58)

### DailySummary Model
Aggregates daily performance metrics.

Fields and types:
- id: integer, primary key, autoincrement
- date: string (unique constraint)
- total_trades: integer (default 0)
- winning_trades: integer (default 0)
- losing_trades: integer (default 0)
- total_profit: float (default 0)
- total_fees: float (default 0)
- total_funding: float (default 0)

Constraints and indexes:
- Primary key on id
- Unique constraint on date
- No explicit indexes beyond primary key

Lifecycle management:
- Computed and emitted by the bot engine at daily reset boundaries
- Used for reporting and notifications

```mermaid
classDiagram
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
```

**Diagram sources**
- [models.py:61-72](file://backend/app/models.py#L61-L72)

**Section sources**
- [models.py:61-72](file://backend/app/models.py#L61-L72)

### Pydantic Schemas
Define API shapes for responses and messages.

- PortfolioResponse: portfolio snapshot fields
- TradeResponse: single trade record fields
- RunningTradeResponse: active trade fields
- BotStatusResponse: operational status fields
- BotActionResponse: action outcome fields
- WebSocketMessage: message envelope for streaming updates

These schemas ensure consistent serialization and validation for API consumers and WebSocket clients.

**Section sources**
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)

### Database Configuration and Initialization
- Async engine configured with SQLite via aiosqlite
- Session factory with expire_on_commit disabled
- Tables created on startup via metadata.create_all
- Dependency injection for endpoints to obtain sessions

Operational details:
- DATABASE_URL configured via settings
- Sessions commit on successful request completion, rollback on exceptions

**Section sources**
- [config.py:25-26](file://backend/app/config.py#L25-L26)
- [database.py:16-27](file://backend/app/database.py#L16-L27)
- [database.py:30-44](file://backend/app/database.py#L30-L44)
- [main.py:34-39](file://backend/app/main.py#L34-L39)

### Data Access Patterns and Query Examples
- Retrieve last N closed trades ordered by exit_time:
  - Query: select Trade where status equals closed, order by exit_time descending, limit N
  - Endpoint: GET /api/trades
  - Implementation reference: [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)

- Real-time streaming via WebSocket:
  - Endpoint: /api/ws
  - Emits portfolio, status, running trade, and recent trades
  - Implementation reference: [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

- Bot state queries:
  - Active trades and portfolio snapshots are served from in-memory state
  - References: [state.py:128-141](file://backend/app/bot/state.py#L128-L141), [state.py:179-187](file://backend/app/bot/state.py#L179-L187)

```mermaid
flowchart TD
Start(["API Request: GET /api/trades"]) --> Build["Build SQLAlchemy Select"]
Build --> Exec["Execute Query"]
Exec --> Fetch["Fetch Scalars"]
Fetch --> Map["Map to Pydantic Schema"]
Map --> Respond["Return JSON Response"]
```

**Diagram sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [schemas.py:18-38](file://backend/app/schemas.py#L18-L38)

**Section sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:128-141](file://backend/app/bot/state.py#L128-L141)

### Data Validation and Business Rules Enforcement
- TradeStatus enum enforces lifecycle states
- Bot engine validates state transitions and writes only closed trades with exit_time and net_profit
- Funding-related windows and thresholds are enforced by strategy and risk manager components
- WebSocket messages are typed via Pydantic for robust client consumption

References:
- Status enum: [models.py:10-16](file://backend/app/models.py#L10-L16)
- Engine closing logic: [engine.py:249-257](file://backend/app/bot/engine.py#L249-L257)
- WebSocket typing: [schemas.py:67-71](file://backend/app/schemas.py#L67-L71)

**Section sources**
- [models.py:10-16](file://backend/app/models.py#L10-L16)
- [engine.py:249-257](file://backend/app/bot/engine.py#L249-L257)
- [schemas.py:67-71](file://backend/app/schemas.py#L67-L71)

### Data Lifecycle Management
- Creation: Trades are created when entries execute
- Updates: Active trades tracked in memory; on exit, net_profit and exit_time are populated and persisted
- Persistence: Completed trades written to the trades table
- Cleanup: Bot engine performs emergency close and clears active trades

References:
- Active trade registration: [engine.py:208-216](file://backend/app/bot/engine.py#L208-L216)
- Completed trade addition: [engine.py:249-257](file://backend/app/bot/engine.py#L249-L257)
- Emergency close clearing: [engine.py:111-113](file://backend/app/bot/engine.py#L111-L113)

**Section sources**
- [engine.py:208-216](file://backend/app/bot/engine.py#L208-L216)
- [engine.py:249-257](file://backend/app/bot/engine.py#L249-L257)
- [engine.py:111-113](file://backend/app/bot/engine.py#L111-L113)

### Sample Data Examples
- Trade record example:
  - Fields include coin, entry_time, exit_time, entry/exit prices, quantity, leverage, notional_value, direction, funding_received, fees_paid, net_profit, status
  - Reference: [schemas.py:18-35](file://backend/app/schemas.py#L18-L35)

- Portfolio snapshot example:
  - Fields include delta_balance, coinswitch_balance, combined_value, current_pnl, today_profit
  - Reference: [schemas.py:9-16](file://backend/app/schemas.py#L9-L16)

- Running trade example:
  - Fields include coin, delta_side, coinswitch_side, notional_value, leverage, time_remaining_seconds, current_pnl, entry_time
  - Reference: [schemas.py:41-50](file://backend/app/schemas.py#L41-L50)

- Bot status example:
  - Fields include status, last_error, uptime_seconds
  - Reference: [schemas.py:53-57](file://backend/app/schemas.py#L53-L57)

**Section sources**
- [schemas.py:9-50](file://backend/app/schemas.py#L9-L50)

## Dependency Analysis
ORM and routing dependencies are straightforward: routes depend on models and database sessions; engine depends on state and models indirectly through state updates.

```mermaid
graph LR
Routes["API Routes"] --> Models["ORM Models"]
Routes --> DB["Async Session Factory"]
Engine["Bot Engine"] --> State["Bot State"]
State --> Routes
Models --> DB
```

**Diagram sources**
- [routes.py:13-21](file://backend/app/api/routes.py#L13-L21)
- [database.py:23-27](file://backend/app/database.py#L23-L27)
- [engine.py:22-60](file://backend/app/bot/engine.py#L22-L60)
- [state.py:46-84](file://backend/app/bot/state.py#L46-L84)

**Section sources**
- [routes.py:13-21](file://backend/app/api/routes.py#L13-L21)
- [database.py:23-27](file://backend/app/database.py#L23-L27)
- [engine.py:22-60](file://backend/app/bot/engine.py#L22-L60)
- [state.py:46-84](file://backend/app/bot/state.py#L46-L84)

## Performance Considerations
- Indexing:
  - coin column in trades table supports filtering by asset
  - Consider adding composite indexes for frequent queries (e.g., coin + status, coin + exit_time)
- Query patterns:
  - Use limit and ordering by exit_time for recent closed trades
  - Prefer scalar loading for lightweight responses
- Asynchronous I/O:
  - Async engine and sessions minimize blocking during database operations
- Caching:
  - Bot state caches portfolio and recent trades; avoid redundant database reads
- Concurrency:
  - Use session dependency with proper commit/rollback to prevent contention
- Storage:
  - SQLite is suitable for development/testing; consider PostgreSQL for production scale

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Database initialization failures:
  - Verify DATABASE_URL and permissions
  - Confirm engine creation and metadata creation steps
  - References: [config.py:25-26](file://backend/app/config.py#L25-L26), [database.py:16-27](file://backend/app/database.py#L16-L27), [database.py:30-33](file://backend/app/database.py#L30-L33)
- Session errors:
  - Ensure get_db dependency yields a session and handles exceptions with rollback
  - Reference: [database.py:36-44](file://backend/app/database.py#L36-L44)
- Trade persistence issues:
  - Confirm bot engine writes only closed trades with exit_time and net_profit
  - Reference: [engine.py:249-257](file://backend/app/bot/engine.py#L249-L257)
- WebSocket connectivity:
  - Validate subscription/unsubscription and queue capacity
  - Reference: [state.py:147-170](file://backend/app/bot/state.py#L147-L170), [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

**Section sources**
- [config.py:25-26](file://backend/app/config.py#L25-L26)
- [database.py:16-27](file://backend/app/database.py#L16-L27)
- [database.py:30-33](file://backend/app/database.py#L30-L33)
- [database.py:36-44](file://backend/app/database.py#L36-L44)
- [engine.py:249-257](file://backend/app/bot/engine.py#L249-L257)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

## Conclusion
The data model layer combines concise SQLAlchemy models with an async engine and in-memory bot state to support real-time trading and historical persistence. Trades capture lifecycle and PnL details, while daily summaries enable periodic reporting. The API and WebSocket provide efficient access patterns, and the design supports scalability improvements such as indexing, session pooling, and storage migration.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Database Schema Diagram
```mermaid
erDiagram
TRADES {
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
DAILY_SUMMARIES {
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
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [models.py:61-72](file://backend/app/models.py#L61-L72)

### Migration Strategies
- Versioned migrations: Adopt Alembic for structured schema evolution
- Backward compatibility: Add nullable columns and defaults for new fields
- Data seeding: Populate initial configurations via settings and startup routines
- Rollback plan: Maintain SQL scripts for reversible changes

[No sources needed since this section provides general guidance]

### Data Retention and Backup Procedures
- Retention: Archive or purge old trade records based on regulatory/compliance needs
- Backups: Periodic SQLite file snapshots; for production, export CSVs or use WAL mode for durability
- Monitoring: Track database size and query performance; alert on anomalies

[No sources needed since this section provides general guidance]