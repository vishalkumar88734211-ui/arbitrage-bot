# API Endpoints

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [routes.py](file://backend/app/api/routes.py)
- [schemas.py](file://backend/app/schemas.py)
- [state.py](file://backend/app/bot/state.py)
- [engine.py](file://backend/app/bot/engine.py)
- [models.py](file://backend/app/models.py)
- [database.py](file://backend/app/database.py)
- [config.py](file://backend/app/config.py)
- [base.py](file://backend/app/exchanges/base.py)
- [App.tsx](file://frontend/src/App.tsx)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [types.ts](file://frontend/src/types.ts)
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
This document provides comprehensive API documentation for the Crypto Arbitrage Bot backend and its WebSocket real-time updates. It covers all REST endpoints for portfolio management, trade execution, bot control, and status monitoring, along with the WebSocket endpoint for live dashboard updates. It also explains response schemas, error handling, and integration patterns with the frontend dashboard.

## Project Structure
The backend is a FastAPI application that exposes REST endpoints and a WebSocket endpoint. The frontend is a React application that consumes REST APIs initially and subscribes to a WebSocket stream for live updates. The bot engine orchestrates trading logic and pushes state updates to WebSocket subscribers via a central state manager.

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>main.py"]
B["API Router<br/>routes.py"]
C["Schemas & Responses<br/>schemas.py"]
D["Bot State Manager<br/>state.py"]
E["Bot Engine<br/>engine.py"]
F["Database & Models<br/>database.py, models.py"]
G["Config<br/>config.py"]
H["Exchange Interfaces<br/>base.py"]
end
subgraph "Frontend"
X["Dashboard App<br/>App.tsx"]
Y["WebSocket Hook<br/>useWebSocket.ts"]
Z["Types<br/>types.ts"]
end
A --> B
B --> C
B --> D
E --> D
E --> F
A --> G
E --> H
X --> Y
X --> Z
X --> B
```

**Diagram sources**
- [main.py:52-71](file://backend/app/main.py#L52-L71)
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- [state.py:46-207](file://backend/app/bot/state.py#L46-L207)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [App.tsx:10-11](file://frontend/src/App.tsx#L10-L11)
- [useWebSocket.ts:8-51](file://frontend/src/hooks/useWebSocket.ts#L8-L51)
- [types.ts:3-51](file://frontend/src/types.ts#L3-L51)

**Section sources**
- [main.py:52-71](file://backend/app/main.py#L52-L71)
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [App.tsx:10-11](file://frontend/src/App.tsx#L10-L11)

## Core Components
- REST API Router: Defines endpoints under /api for portfolio, trades, running trades, bot status, and bot control actions.
- WebSocket Endpoint: Provides real-time updates to subscribed clients.
- Schemas: Pydantic models defining request/response shapes for REST and WebSocket messages.
- Bot State Manager: Central runtime state shared between engine and API.
- Bot Engine: Implements the trading loop, entry/exit logic, and broadcasts state updates.
- Database: SQLAlchemy models and async session management for persisted trades.
- Frontend Integration: React dashboard consuming REST and WebSocket streams.

**Section sources**
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- [state.py:46-207](file://backend/app/bot/state.py#L46-L207)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [database.py:10-45](file://backend/app/database.py#L10-L45)

## Architecture Overview
The backend initializes the database and bot engine on startup, registers API routes, and exposes:
- REST endpoints for portfolio snapshots, trade history, running trades, bot status, and bot control actions.
- A WebSocket endpoint that streams portfolio, status, running trade, and recent trades to clients.
The frontend connects to the REST endpoints initially and subscribes to the WebSocket for live updates. The bot engine periodically updates state and broadcasts messages to WebSocket subscribers.

```mermaid
sequenceDiagram
participant FE as "Frontend App<br/>App.tsx"
participant WS as "WebSocket<br/>routes.py"
participant BE as "Bot Engine<br/>engine.py"
participant BM as "Bot State<br/>state.py"
FE->>WS : "Connect ws : //host : port/api/ws"
WS->>BM : "subscribe_ws()"
WS-->>FE : "Send initial state : <br/>portfolio, status, trades, running_trade"
BE->>BM : "_broadcast_state()"
BM-->>WS : "Queue messages"
WS-->>FE : "Receive updates : <br/>portfolio, status, trades, running_trade"
FE->>BE : "POST /api/bot/* actions"
```

**Diagram sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [App.tsx:60-83](file://frontend/src/App.tsx#L60-L83)

## Detailed Component Analysis

### REST Endpoints

#### GET /api/portfolio
- Purpose: Retrieve current portfolio snapshot with balances and PnL.
- Authentication: Not applicable (no auth configured).
- Request: No body.
- Response: PortfolioResponse model.
  - Fields: delta_balance, coinswitch_balance, combined_value, current_pnl, today_profit.
- Example usage:
  - curl: curl http://host:port/api/portfolio
  - Frontend: axios.get('/api/portfolio')

**Section sources**
- [routes.py:41-44](file://backend/app/api/routes.py#L41-L44)
- [schemas.py:9-16](file://backend/app/schemas.py#L9-L16)

#### GET /api/trades
- Purpose: Retrieve last N completed trades.
- Authentication: Not applicable.
- Query parameters:
  - limit: integer, default 5.
- Response: Array of TradeResponse.
  - Fields: id, coin, entry_time, exit_time, delta_entry_price, coinswitch_entry_price, delta_exit_price, coinswitch_exit_price, quantity, leverage, notional_value, direction, funding_received, fees_paid, net_profit, status.
- Example usage:
  - curl: curl "http://host:port/api/trades?limit=5"

**Section sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [schemas.py:18-39](file://backend/app/schemas.py#L18-L39)
- [models.py:19-58](file://backend/app/models.py#L19-L58)

#### GET /api/running
- Purpose: Retrieve currently active trades.
- Authentication: Not applicable.
- Response: JSON object with a trades array containing active trade entries.
- Example usage:
  - curl: curl http://host:port/api/running

**Section sources**
- [routes.py:67-71](file://backend/app/api/routes.py#L67-L71)
- [state.py:189-203](file://backend/app/bot/state.py#L189-L203)

#### GET /api/status
- Purpose: Retrieve current bot operational status.
- Authentication: Not applicable.
- Response: BotStatusResponse.
  - Fields: status ("stopped", "running", "paused"), last_error, uptime_seconds.
- Example usage:
  - curl: curl http://host:port/api/status

**Section sources**
- [routes.py:77-81](file://backend/app/api/routes.py#L77-L81)
- [schemas.py:53-58](file://backend/app/schemas.py#L53-L58)
- [state.py:171-177](file://backend/app/bot/state.py#L171-L177)

#### POST /api/bot/start
- Purpose: Start the trading bot.
- Authentication: Not applicable.
- Response: BotActionResponse.
  - Fields: success, message, new_status.
- Validation:
  - Returns error if bot engine is not initialized.
  - Returns error if bot is already running.
- Example usage:
  - curl: curl -X POST http://host:port/api/bot/start

**Section sources**
- [routes.py:87-103](file://backend/app/api/routes.py#L87-L103)
- [engine.py:65-78](file://backend/app/bot/engine.py#L65-L78)
- [state.py:85-90](file://backend/app/bot/state.py#L85-L90)

#### POST /api/bot/pause
- Purpose: Pause the trading bot.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Validation:
  - Returns error if bot engine is not initialized.
  - Returns error if bot is not running.
- Example usage:
  - curl: curl -X POST http://host:port/api/bot/pause

**Section sources**
- [routes.py:106-122](file://backend/app/api/routes.py#L106-L122)
- [engine.py:79-84](file://backend/app/bot/engine.py#L79-L84)
- [state.py:92-95](file://backend/app/bot/state.py#L92-L95)

#### POST /api/bot/resume
- Purpose: Resume the paused trading bot.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Validation:
  - Returns error if bot engine is not initialized.
  - Returns error if bot is not paused.
- Example usage:
  - curl: curl -X POST http://host:port/api/bot/resume

**Section sources**
- [routes.py:125-141](file://backend/app/api/routes.py#L125-L141)
- [engine.py:85-89](file://backend/app/bot/engine.py#L85-L89)
- [state.py:97-100](file://backend/app/bot/state.py#L97-L100)

#### POST /api/bot/emergency-close
- Purpose: Emergency close all positions on both exchanges.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Validation:
  - Returns error if bot engine is not initialized.
- Example usage:
  - curl: curl -X POST http://host:port/api/bot/emergency-close

**Section sources**
- [routes.py:144-157](file://backend/app/api/routes.py#L144-L157)
- [engine.py:104-120](file://backend/app/bot/engine.py#L104-L120)

#### POST /api/bot/stop
- Purpose: Stop the trading bot completely.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Validation:
  - Returns error if bot engine is not initialized.
- Example usage:
  - curl: curl -X POST http://host:port/api/bot/stop

**Section sources**
- [routes.py:160-171](file://backend/app/api/routes.py#L160-L171)
- [engine.py:91-102](file://backend/app/bot/engine.py#L91-L102)

### WebSocket Endpoint

#### Endpoint: ws://host:port/api/ws
- Purpose: Real-time updates for the dashboard.
- Message types:
  - portfolio: data is a PortfolioResponse-like object.
  - status: data is a BotStatusResponse-like object.
  - trades: data contains trades array (up to last N).
  - running_trade: data is the latest active trade.
  - ping: keepalive heartbeat.
- Initial state: On connect, the server sends portfolio, status, trades, and running_trade if available.
- Streaming: Subsequent updates are pushed whenever the bot engine broadcasts state changes.
- Connection management:
  - Automatic reconnection in the frontend hook with 3-second backoff.
  - Timeout handling: server sends ping keepalive if no update within 30 seconds.

```mermaid
sequenceDiagram
participant FE as "Frontend Hook<br/>useWebSocket.ts"
participant WS as "Server ws<br/>routes.py"
participant BM as "Bot State<br/>state.py"
FE->>WS : "Connect"
WS->>BM : "subscribe_ws()"
WS-->>FE : "Initial : portfolio, status, trades, running_trade"
loop Every cycle
BM-->>WS : "broadcast_ws(type, data)"
WS-->>FE : "type='portfolio'|'status'|'trades'|'running_trade'"
end
alt Timeout 30s
WS-->>FE : "type='ping'"
end
FE->>WS : "Close/Disconnect"
WS->>BM : "unsubscribe_ws()"
```

**Diagram sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)

**Section sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)
- [types.ts:47-50](file://frontend/src/types.ts#L47-L50)

### Data Models and Schemas

#### PortfolioResponse
- Fields: delta_balance, coinswitch_balance, combined_value, current_pnl, today_profit.

#### TradeResponse
- Fields: id, coin, entry_time, exit_time, delta_entry_price, coinswitch_entry_price, delta_exit_price, coinswitch_exit_price, quantity, leverage, notional_value, direction, funding_received, fees_paid, net_profit, status.

#### RunningTradeResponse
- Fields: coin, delta_side, coinswitch_side, notional_value, leverage, time_remaining_seconds, current_pnl, entry_time.

#### BotStatusResponse
- Fields: status, last_error, uptime_seconds.

#### BotActionResponse
- Fields: success, message, new_status.

#### WebSocketMessage
- Fields: type, data.

**Section sources**
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)

### Database Models

#### Trade
- Columns: id, coin, entry_time, exit_time, delta_entry_price, coinswitch_entry_price, delta_exit_price, coinswitch_exit_price, quantity, leverage, notional_value, direction, funding_received, fees_paid, net_profit, status (TradeStatus).

#### DailySummary
- Columns: id, date, total_trades, winning_trades, losing_trades, total_profit, total_fees, total_funding.

**Section sources**
- [models.py:19-73](file://backend/app/models.py#L19-L73)

### Exchange Interface
The bot interacts with exchanges via an abstract interface that defines methods for balances, pricing, funding rates, leverage, order placement, position closing, and open positions.

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)

## Dependency Analysis
The backend composes several modules:
- FastAPI app initializes database and bot engine, registers routes, and applies CORS.
- API router depends on bot state for read operations and the bot engine for control actions.
- Bot engine depends on exchange adapters, strategies, risk manager, and state manager.
- Database provides async sessions and persists trades.
- Frontend integrates REST and WebSocket to render dashboard components.

```mermaid
graph LR
Routes["routes.py"] --> State["state.py"]
Routes --> Schemas["schemas.py"]
Routes --> DB["database.py"]
Engine["engine.py"] --> State
Engine --> Models["models.py"]
Engine --> Exch["base.py"]
AppMain["main.py"] --> Routes
AppMain --> Engine
AppMain --> DB
Front["App.tsx"] --> Routes
Front --> WS["useWebSocket.ts"]
```

**Diagram sources**
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [state.py:46-207](file://backend/app/bot/state.py#L46-L207)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [main.py:52-71](file://backend/app/main.py#L52-L71)
- [App.tsx:10-11](file://frontend/src/App.tsx#L10-L11)
- [useWebSocket.ts:8-51](file://frontend/src/hooks/useWebSocket.ts#L8-L51)

**Section sources**
- [routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-207](file://backend/app/bot/state.py#L46-L207)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [main.py:52-71](file://backend/app/main.py#L52-L71)
- [App.tsx:10-11](file://frontend/src/App.tsx#L10-L11)
- [useWebSocket.ts:8-51](file://frontend/src/hooks/useWebSocket.ts#L8-L51)

## Performance Considerations
- WebSocket batching: The bot engine broadcasts state updates every scan cycle; clients receive consolidated updates.
- Queue sizing: WebSocket subscriber queues are bounded; slow consumers are removed to prevent memory leaks.
- Database queries: Trade history retrieval limits results to reduce payload size.
- Frontend polling: The dashboard performs initial REST fetches and periodic retries while streaming updates via WebSocket.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health checks:
  - GET /: Basic health and metadata.
  - GET /health: Includes bot engine presence and status.
- WebSocket connectivity:
  - The frontend hook automatically reconnects on close with exponential backoff.
  - The server sends ping keepalives to detect liveness.
- Error responses:
  - Bot control endpoints return BotActionResponse with success=false and message on failure conditions.
  - The bot state tracks last_error for display in status.
- Logging:
  - Backend logs initialization, shutdown, and errors during WebSocket handling and bot loop.

**Section sources**
- [main.py:73-89](file://backend/app/main.py#L73-L89)
- [routes.py:87-103](file://backend/app/api/routes.py#L87-L103)
- [routes.py:106-122](file://backend/app/api/routes.py#L106-L122)
- [routes.py:125-141](file://backend/app/api/routes.py#L125-L141)
- [routes.py:144-157](file://backend/app/api/routes.py#L144-L157)
- [routes.py:160-171](file://backend/app/api/routes.py#L160-L171)
- [state.py:171-177](file://backend/app/bot/state.py#L171-L177)
- [useWebSocket.ts:34-50](file://frontend/src/hooks/useWebSocket.ts#L34-L50)

## Conclusion
The backend provides a clean REST API and a robust WebSocket stream to power a real-time trading dashboard. The bot engine encapsulates trading logic and state synchronization, while the frontend efficiently consumes both REST and WebSocket feeds to present portfolio, trades, and bot controls.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Usage Examples (HTTP)
- Get portfolio: curl http://host:port/api/portfolio
- Get recent trades: curl "http://host:port/api/trades?limit=5"
- Get running trades: curl http://host:port/api/running
- Get bot status: curl http://host:port/api/status
- Start bot: curl -X POST http://host:port/api/bot/start
- Pause bot: curl -X POST http://host:port/api/bot/pause
- Resume bot: curl -X POST http://host:port/api/bot/resume
- Emergency close: curl -X POST http://host:port/api/bot/emergency-close
- Stop bot: curl -X POST http://host:port/api/bot/stop

### WebSocket Message Types
- portfolio: Initial and subsequent portfolio snapshots.
- status: Operational status and uptime.
- trades: Recent completed trades (limited).
- running_trade: Current active trade details.
- ping: Keepalive heartbeat.

### Frontend Integration Notes
- REST base URL and WebSocket URL are configured in the dashboard.
- The dashboard fetches initial data via REST and subscribes to WebSocket for live updates.
- The WebSocket hook handles automatic reconnection and message parsing.

**Section sources**
- [App.tsx:10-11](file://frontend/src/App.tsx#L10-L11)
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)
- [types.ts:47-50](file://frontend/src/types.ts#L47-L50)