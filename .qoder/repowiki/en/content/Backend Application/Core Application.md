# Core Application

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [config.py](file://backend/app/config.py)
- [database.py](file://backend/app/database.py)
- [routes.py](file://backend/app/api/routes.py)
- [engine.py](file://backend/app/bot/engine.py)
- [state.py](file://backend/app/bot/state.py)
- [base.py](file://backend/app/exchanges/base.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [models.py](file://backend/app/models.py)
- [schemas.py](file://backend/app/schemas.py)
- [docker-compose.yml](file://docker-compose.yml)
- [Dockerfile](file://backend/Dockerfile)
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
This document explains the core FastAPI application architecture for the Crypto Arbitrage Bot. It covers application initialization, lifespan management with asynccontextmanager, dependency injection patterns, configuration management, database initialization and SQLAlchemy setup, logging configuration, error handling strategies, and CORS middleware setup. It also provides practical examples of the startup sequence, shutdown procedures, and integration patterns between the bot engine and API routes.

## Project Structure
The backend is organized around a FastAPI application with modular components:
- Application entry point initializes the app, lifespan, routes, and bot engine.
- Configuration loads environment variables into typed settings.
- Database provides async SQLAlchemy engine and session factory.
- API routes expose REST endpoints and WebSocket for the dashboard.
- Bot engine coordinates trading logic, state management, and notifications.
- Strategy and exchange modules encapsulate trading logic and exchange interfaces.
- Models and schemas define persistence and API serialization.

```mermaid
graph TB
subgraph "FastAPI App"
M["main.py"]
R["api/routes.py"]
S["schemas.py"]
D["database.py"]
C["config.py"]
end
subgraph "Bot Engine"
E["bot/engine.py"]
ST["bot/state.py"]
ARB["strategy/arbitrage.py"]
EX["exchanges/base.py"]
end
subgraph "Persistence"
MD["models.py"]
end
M --> D
M --> R
M --> E
R --> D
R --> S
E --> ARB
E --> ST
E --> EX
D --> MD
```

**Diagram sources**
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)

**Section sources**
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)

## Core Components
- Application entry and lifespan: Initializes logging, database, creates the bot engine, registers routes, and sets CORS middleware. Uses asynccontextmanager for startup/shutdown.
- Configuration: Typed settings loaded from environment variables (.env) using pydantic-settings.
- Database: Async SQLAlchemy engine and session factory configured with SQLite (aiosqlite).
- API routes: REST endpoints and WebSocket for portfolio, trades, bot controls, and live updates.
- Bot engine: Orchestrates scanning, entry/exit, and monitoring phases with state management and notifications.
- Strategy and exchanges: Abstract exchange interface and arbitrage strategy coordinating simultaneous orders and PnL calculation.
- Models and schemas: SQLAlchemy ORM models and Pydantic schemas for persistence and API responses.

**Section sources**
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [config.py:1-45](file://backend/app/config.py#L1-L45)
- [database.py:1-45](file://backend/app/database.py#L1-L45)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)

## Architecture Overview
The application follows a layered architecture:
- FastAPI layer handles HTTP requests, WebSocket connections, and dependency injection.
- Business logic layer (bot engine, strategy) encapsulates trading orchestration.
- Persistence layer (SQLAlchemy) stores trade records.
- Exchange abstraction enables pluggable exchange adapters.

```mermaid
graph TB
Client["Dashboard UI"]
API["FastAPI App<br/>main.py"]
Routes["API Routes<br/>routes.py"]
DB["Database<br/>database.py"]
Engine["Bot Engine<br/>bot/engine.py"]
State["Bot State<br/>bot/state.py"]
Strategy["Arbitrage Strategy<br/>strategy/arbitrage.py"]
Exchanges["Exchange Interface<br/>exchanges/base.py"]
Client --> API
API --> Routes
Routes --> DB
Routes --> State
Routes --> Engine
Engine --> Strategy
Engine --> Exchanges
Strategy --> DB
```

**Diagram sources**
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [database.py:1-45](file://backend/app/database.py#L1-L45)

## Detailed Component Analysis

### Application Initialization and Lifespan Management
- Logging is configured at module level with a basicConfig pattern.
- An async lifespan manager coordinates startup and shutdown:
  - On startup: initializes the database and creates the bot engine, then yields control to the app.
  - On shutdown: triggers bot engine cleanup.
- CORS middleware is added globally for cross-origin requests from the React dashboard.
- Health endpoints provide status checks.

```mermaid
sequenceDiagram
participant Uvicorn as "Uvicorn ASGI Server"
participant App as "FastAPI App (main.py)"
participant DB as "Database (database.py)"
participant Engine as "BotEngine (bot/engine.py)"
Uvicorn->>App : "Load app with lifespan"
App->>DB : "init_db()"
DB-->>App : "Tables created"
App->>Engine : "Create BotEngine()"
App-->>Uvicorn : "Ready"
Uvicorn-->>App : "Requests accepted"
App->>Engine : "Cleanup on shutdown"
App-->>Uvicorn : "Shutdown complete"
```

**Diagram sources**
- [main.py:28-50](file://backend/app/main.py#L28-L50)
- [database.py:30-34](file://backend/app/database.py#L30-L34)
- [engine.py:294-300](file://backend/app/bot/engine.py#L294-L300)

**Section sources**
- [main.py:16-50](file://backend/app/main.py#L16-L50)
- [database.py:30-34](file://backend/app/database.py#L30-L34)
- [engine.py:294-300](file://backend/app/bot/engine.py#L294-L300)

### Dependency Injection Patterns
- Database session injection: The get_db dependency provides an AsyncSession via async context manager, committing on success and rolling back on exceptions.
- Route-to-engine dependency: The API routes receive a reference to the bot engine via a setter function invoked during app startup.
- Settings injection: Routes and engine consume typed settings from the global settings instance.

```mermaid
flowchart TD
Start(["Route Handler"]) --> GetDB["Depends(get_db): AsyncSession"]
GetDB --> UseDB["Execute SQL statements"]
UseDB --> Commit{"Exception?"}
Commit --> |No| CommitOK["Commit session"]
Commit --> |Yes| Rollback["Rollback session"]
Rollback --> Raise["Re-raise exception"]
CommitOK --> End(["Return response"])
```

**Diagram sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [database.py:36-45](file://backend/app/database.py#L36-L45)

**Section sources**
- [routes.py:13-14](file://backend/app/api/routes.py#L13-L14)
- [routes.py:32-36](file://backend/app/api/routes.py#L32-L36)
- [database.py:36-45](file://backend/app/database.py#L36-L45)

### Configuration Management and Environment Variables
- Settings class defines all configuration keys with defaults and environment loading via pydantic-settings.
- Environment file encoding is UTF-8, and the .env file is loaded automatically.
- Keys include exchange credentials, Telegram settings, database URL, trading parameters, and server host/port.

```mermaid
classDiagram
class Settings {
+DELTA_API_KEY : str
+DELTA_API_SECRET : str
+DELTA_BASE_URL : str
+COINSWITCH_API_KEY : str
+COINSWITCH_API_SECRET : str
+TELEGRAM_BOT_TOKEN : str
+TELEGRAM_CHAT_ID : str
+DATABASE_URL : str
+PRICE_DIFF_THRESHOLD : float
+CAPITAL_RATIO : float
+FUNDING_ENTRY_WINDOW_MINUTES : int
+FUNDING_EXIT_WINDOW_MINUTES : int
+BACKEND_HOST : str
+BACKEND_PORT : int
}
Settings --> "loads from" ".env"
```

**Diagram sources**
- [config.py:9-44](file://backend/app/config.py#L9-L44)

**Section sources**
- [config.py:9-44](file://backend/app/config.py#L9-L44)

### Database Initialization and SQLAlchemy Setup
- Async SQLAlchemy engine is created with the DATABASE_URL setting.
- A declarative base class is used for ORM models.
- An async session factory is configured with expire_on_commit disabled.
- init_db creates all tables defined in models.
- get_db provides a dependency that yields a scoped async session and handles commit/rollback.

```mermaid
classDiagram
class Base {
<<DeclarativeBase>>
}
class engine {
+create_async_engine(url, echo, future)
}
class AsyncSessionLocal {
+async_sessionmaker(engine, class_=AsyncSession, expire_on_commit)
}
class init_db {
+create_all()
}
class get_db {
+AsyncSession
}
Base <|-- Trade
Base <|-- DailySummary
engine <.. AsyncSessionLocal
engine <.. init_db
AsyncSessionLocal <.. get_db
```

**Diagram sources**
- [database.py:10-27](file://backend/app/database.py#L10-L27)
- [database.py:30-34](file://backend/app/database.py#L30-L34)
- [database.py:36-45](file://backend/app/database.py#L36-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

**Section sources**
- [database.py:10-27](file://backend/app/database.py#L10-L27)
- [database.py:30-34](file://backend/app/database.py#L30-L34)
- [database.py:36-45](file://backend/app/database.py#L36-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

### Logging Configuration
- Logging is configured at module import time with a standard format and INFO level.
- Loggers are used across main, routes, engine, and state modules for operational visibility.

**Section sources**
- [main.py:16-22](file://backend/app/main.py#L16-L22)
- [routes.py:24](file://backend/app/api/routes.py#L24)
- [engine.py:19](file://backend/app/bot/engine.py#L19)
- [state.py:13](file://backend/app/bot/state.py#L13)

### Error Handling Strategies
- Database dependency wraps operations in a try/except block, committing on success and rolling back on exceptions, then re-raising.
- Bot engine main loop catches exceptions, logs errors, updates state, notifies via Telegram, and backoffs briefly before retrying.
- API routes validate bot engine presence and operational state before executing control actions, returning structured responses.

```mermaid
flowchart TD
A["Database Operation"] --> B{"Exception?"}
B --> |No| C["Commit session"]
B --> |Yes| D["Rollback session"]
D --> E["Re-raise"]
C --> F["Success Response"]
```

**Diagram sources**
- [database.py:36-45](file://backend/app/database.py#L36-L45)

**Section sources**
- [database.py:36-45](file://backend/app/database.py#L36-L45)
- [engine.py:154-162](file://backend/app/bot/engine.py#L154-L162)
- [routes.py:87-103](file://backend/app/api/routes.py#L87-L103)

### CORS Middleware Setup
- CORSMiddleware is added with permissive origins, credentials, methods, and headers for development.
- Production deployments should restrict allow_origins to trusted domains.

**Section sources**
- [main.py:60-67](file://backend/app/main.py#L60-L67)

### API Routes and WebSocket Integration
- REST endpoints provide portfolio, trade history, running trades, and bot status.
- Bot control endpoints delegate to the bot engine instance.
- WebSocket endpoint streams portfolio, status, running trade, and recent trades to subscribed clients.

```mermaid
sequenceDiagram
participant Client as "Dashboard Client"
participant Router as "APIRouter (routes.py)"
participant State as "BotState (state.py)"
participant Engine as "BotEngine (bot/engine.py)"
Client->>Router : "GET /api/portfolio"
Router->>State : "get_portfolio_dict()"
State-->>Router : "Portfolio data"
Router-->>Client : "PortfolioResponse"
Client->>Router : "POST /api/bot/start"
Router->>Engine : "start()"
Engine-->>Router : "Started"
Router-->>Client : "BotActionResponse"
Client->>Router : "WebSocket /api/ws"
Router->>State : "subscribe_ws()"
State-->>Router : "Queue"
Router-->>Client : "Initial state + stream updates"
```

**Diagram sources**
- [routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [routes.py:87-172](file://backend/app/api/routes.py#L87-L172)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:65-78](file://backend/app/bot/engine.py#L65-L78)

**Section sources**
- [routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [routes.py:87-172](file://backend/app/api/routes.py#L87-L172)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:65-78](file://backend/app/bot/engine.py#L65-L78)

### Bot Engine and Strategy Integration
- BotEngine composes exchange adapters, funding monitor, risk manager, and strategy.
- It runs an asynchronous main loop that periodically updates portfolio, checks exits, scans entries, and broadcasts state.
- ArbitrageStrategy coordinates simultaneous orders, validates trades, calculates PnL, and persists trade records.

```mermaid
classDiagram
class BotEngine {
+start()
+pause()
+resume()
+stop()
+emergency_close()
+cleanup()
}
class ArbitrageStrategy {
+scan_opportunities()
+execute_entry(symbol, params)
+execute_exit(symbol)
+get_active_trades()
}
class BotState {
+start()
+pause()
+resume()
+stop()
+broadcast_ws()
}
class BaseExchange {
<<abstract>>
+place_order()
+close_position()
}
BotEngine --> ArbitrageStrategy
BotEngine --> BotState
ArbitrageStrategy --> BaseExchange
```

**Diagram sources**
- [engine.py:22-60](file://backend/app/bot/engine.py#L22-L60)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [state.py:46-112](file://backend/app/bot/state.py#L46-L112)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)

**Section sources**
- [engine.py:22-60](file://backend/app/bot/engine.py#L22-L60)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [state.py:46-112](file://backend/app/bot/state.py#L46-L112)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)

### Practical Examples

#### Application Startup Sequence
- Load settings from .env.
- Initialize logging.
- Create async SQLAlchemy engine and tables.
- Instantiate BotEngine and inject into API routes.
- Register routers and middleware.
- Serve via Uvicorn.

**Section sources**
- [main.py:16-50](file://backend/app/main.py#L16-L50)
- [config.py:9-44](file://backend/app/config.py#L9-L44)
- [database.py:15-34](file://backend/app/database.py#L15-L34)
- [routes.py:32-36](file://backend/app/api/routes.py#L32-L36)

#### Shutdown Procedures
- On shutdown, the lifespan manager calls bot engine cleanup, which stops the loop and closes exchange connections.

**Section sources**
- [main.py:45-49](file://backend/app/main.py#L45-L49)
- [engine.py:294-300](file://backend/app/bot/engine.py#L294-L300)

#### Integration Patterns with Bot Engine and API Routes
- API routes depend on the bot engine reference set during startup.
- WebSocket streaming uses BotState’s publish-subscribe mechanism.

**Section sources**
- [routes.py:28-36](file://backend/app/api/routes.py#L28-L36)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

## Dependency Analysis
External dependencies include FastAPI, Uvicorn, SQLAlchemy asyncio, aiosqlite, Pydantic, pydantic-settings, httpx, websockets, python-dotenv, and aiohttp. These are declared in requirements.txt and used across the application.

```mermaid
graph TB
Req["requirements.txt"]
FastAPI["fastapi==0.109.2"]
Uvicorn["uvicorn[standard]==0.27.1"]
SQLA["sqlalchemy[asyncio]==2.0.27"]
AioSQLite["aiosqlite==0.20.0"]
Pydantic["pydantic==2.6.1"]
PydanticSettings["pydantic-settings==2.1.0"]
Httpx["httpx==0.27.0"]
Websockets["websockets==12.0"]
DotEnv["python-dotenv==1.0.1"]
AioHttp["aiohttp==3.9.3"]
Req --> FastAPI
Req --> Uvicorn
Req --> SQLA
Req --> AioSQLite
Req --> Pydantic
Req --> PydanticSettings
Req --> Httpx
Req --> Websockets
Req --> DotEnv
Req --> AioHttp
```

**Diagram sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

**Section sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

## Performance Considerations
- Asynchronous operations: Use of asyncio and aiosqlite ensures non-blocking IO for database and exchange interactions.
- Session management: get_db scopes sessions per request and commits or rolls back appropriately to prevent long-running transactions.
- Simultaneous order execution: The strategy uses asyncio.gather to place orders concurrently, reducing latency.
- Connection pooling: The async engine is configured with default pool settings; consider tuning pool_size and max_overflow for production workloads.
- Logging overhead: Logging is configured at INFO level; adjust levels in production to reduce overhead.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Database initialization failures: Verify DATABASE_URL and ensure the async engine connects; check table creation in init_db.
- Missing environment variables: Confirm .env file presence and correctness; settings load from env_file.
- WebSocket disconnects: The WebSocket handler sends periodic keepalive messages and cleans up dead queues.
- Bot engine errors: The main loop logs exceptions, updates last_error, and notifies via Telegram; review logs for detailed error messages.
- CORS issues: Adjust allow_origins in production to match the frontend origin.

**Section sources**
- [database.py:30-34](file://backend/app/database.py#L30-L34)
- [config.py:38-41](file://backend/app/config.py#L38-L41)
- [routes.py:213-216](file://backend/app/api/routes.py#L213-L216)
- [engine.py:154-162](file://backend/app/bot/engine.py#L154-L162)
- [main.py:60-67](file://backend/app/main.py#L60-L67)

## Conclusion
The application employs a clean separation of concerns with FastAPI managing HTTP and WebSocket interactions, SQLAlchemy handling persistence, and the bot engine orchestrating trading logic. The async lifespan manager, typed settings, and dependency injection patterns provide a robust foundation for startup, operation, and shutdown. Proper configuration, logging, and error handling enable reliable operation in production environments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Deployment Notes
- Docker Compose builds backend and frontend images, mounts volumes for code and SQLite data, and exposes ports for local development.
- The backend service uses Uvicorn with reload enabled for development; adjust command and environment for production.

**Section sources**
- [docker-compose.yml:1-40](file://docker-compose.yml#L1-L40)
- [Dockerfile:1-22](file://backend/Dockerfile#L1-L22)