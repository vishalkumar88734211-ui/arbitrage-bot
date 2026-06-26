# API Reference

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [routes.py](file://backend/app/api/routes.py)
- [schemas.py](file://backend/app/schemas.py)
- [state.py](file://backend/app/bot/state.py)
- [engine.py](file://backend/app/bot/engine.py)
- [models.py](file://backend/app/models.py)
- [config.py](file://backend/app/config.py)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [types.ts](file://frontend/src/types.ts)
- [docker-compose.yml](file://docker-compose.yml)
- [base.py](file://backend/app/exchanges/base.py)
- [telegram.py](file://backend/app/notifications/telegram.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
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
This document provides a comprehensive API reference for the Crypto Arbitrage Bot backend. It covers REST endpoints for retrieving portfolio data, trade history, running trades, and bot status, as well as bot control operations. It also documents the WebSocket endpoint used by the dashboard for real-time updates, including message formats, event types, and connection handling. Security, rate limiting, and versioning considerations are included to ensure safe and stable integrations.

## Project Structure
The backend is a FastAPI application that exposes REST endpoints and a WebSocket endpoint. The frontend dashboard connects to the WebSocket for live updates and uses REST endpoints for explicit reads. The bot engine orchestrates trading logic and pushes state updates to subscribed WebSocket clients.

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>main.py"]
B["REST Router<br/>routes.py"]
C["Bot State<br/>state.py"]
D["Bot Engine<br/>engine.py"]
E["Schemas<br/>schemas.py"]
F["Models<br/>models.py"]
G["Config<br/>config.py"]
H["Exchanges Base<br/>base.py"]
I["Notifications<br/>telegram.py"]
J["Strategy<br/>arbitrage.py"]
K["Funding Monitor<br/>funding_monitor.py"]
end
subgraph "Frontend"
L["useWebSocket Hook<br/>useWebSocket.ts"]
M["Types<br/>types.ts"]
end
A --> B
B --> C
B --> D
B --> E
B --> F
D --> C
D --> J
D --> K
D --> H
D --> I
L --> |"WebSocket"| B
M --> L
```

**Diagram sources**
- [main.py:52-100](file://backend/app/main.py#L52-L100)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)
- [types.ts:47-51](file://frontend/src/types.ts#L47-L51)

**Section sources**
- [main.py:52-100](file://backend/app/main.py#L52-L100)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [docker-compose.yml:1-40](file://docker-compose.yml#L1-L40)

## Core Components
- REST Router: Defines all HTTP endpoints under /api, including portfolio, trades, running trades, status, and bot control actions.
- Bot State: Central runtime state shared between the engine and API, including portfolio snapshots, active trades, completed trades, and WebSocket subscriptions.
- Bot Engine: Implements the trading loop, entry/exit logic, and broadcasts state updates to WebSocket clients.
- Schemas: Pydantic models defining request/response shapes for API endpoints.
- Models: SQLAlchemy ORM models for persisted trade records.
- Frontend WebSocket Hook: Provides automatic reconnection and message handling for the dashboard.

Key capabilities:
- Real-time streaming via WebSocket for portfolio, status, running trades, and recent trades.
- REST reads for historical trade data and current bot status.
- Bot lifecycle controls: start, pause, resume, emergency close, stop.

**Section sources**
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)

## Architecture Overview
The backend initializes the database and bot engine on startup, registers REST routes, and exposes a WebSocket endpoint. The bot engine periodically updates state and broadcasts messages to all subscribed clients. The frontend connects to the WebSocket for live updates and uses REST endpoints for explicit reads.

```mermaid
sequenceDiagram
participant Client as "Dashboard Client"
participant API as "FastAPI Router<br/>routes.py"
participant State as "BotState<br/>state.py"
participant Engine as "BotEngine<br/>engine.py"
Client->>API : "GET /api/portfolio"
API->>State : "get_portfolio_dict()"
State-->>API : "PortfolioResponse payload"
API-->>Client : "200 OK + JSON"
Client->>API : "GET /api/status"
API->>State : "get_status_dict()"
State-->>API : "BotStatusResponse payload"
API-->>Client : "200 OK + JSON"
Client->>API : "GET /api/trades?limit=N"
API->>API : "Query database for closed trades"
API-->>Client : "200 OK + JSON array"
Client->>API : "GET /api/running"
API->>State : "get_active_trades_list()"
State-->>API : "Active trades list"
API-->>Client : "200 OK + JSON"
Client->>API : "POST /api/bot/start"
API->>Engine : "start()"
Engine-->>State : "start()"
Engine-->>API : "BotActionResponse"
API-->>Client : "200 OK + JSON"
Client->>API : "WebSocket /api/ws"
API->>State : "subscribe_ws()"
State-->>API : "Queue for messages"
API-->>Client : "Accept + Initial state"
loop "Streaming updates"
Engine->>State : "broadcast_ws(...)"
State-->>API : "Push to queue"
API-->>Client : "JSON message"
end
```

**Diagram sources**
- [routes.py:41-222](file://backend/app/api/routes.py#L41-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:122-280](file://backend/app/bot/engine.py#L122-L280)
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)

## Detailed Component Analysis

### REST Endpoints

#### GET /api/portfolio
- Description: Returns the current portfolio snapshot with balances and PnL.
- Authentication: Not applicable (no auth middleware configured).
- Request: No query parameters.
- Response: PortfolioResponse model.
  - Fields: delta_balance, coinswitch_balance, combined_value, current_pnl, today_profit.
- Example response shape:
  - {
    "delta_balance": 0.0,
    "coinswitch_balance": 0.0,
    "combined_value": 0.0,
    "current_pnl": 0.0,
    "today_profit": 0.0
  }

**Section sources**
- [routes.py:41-45](file://backend/app/api/routes.py#L41-L45)
- [schemas.py:9-16](file://backend/app/schemas.py#L9-L16)
- [state.py:179-187](file://backend/app/bot/state.py#L179-L187)

#### GET /api/trades
- Description: Retrieves the most recent closed trades.
- Authentication: Not applicable.
- Query parameters:
  - limit: integer, default 5, max 100.
- Response: Array of TradeResponse.
  - Fields include id, coin, timestamps, prices, quantities, leverage, notional_value, direction, funding_received, fees_paid, net_profit, status.
- Example response shape:
  - [
    {
      "id": 1,
      "coin": "BTCUSDT",
      "entry_time": "2025-01-01T00:00:00Z",
      "exit_time": "2025-01-01T01:00:00Z",
      "delta_entry_price": 10000.0,
      "coinswitch_entry_price": 10005.0,
      "delta_exit_price": 10002.0,
      "coinswitch_exit_price": 10003.0,
      "quantity": 0.1,
      "leverage": 10,
      "notional_value": 1000.0,
      "direction": "long_delta_short_cs",
      "funding_received": 0.0,
      "fees_paid": 0.0,
      "net_profit": 1.0,
      "status": "closed"
    }
  ]

**Section sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [schemas.py:18-39](file://backend/app/schemas.py#L18-L39)
- [models.py:19-58](file://backend/app/models.py#L19-L58)

#### GET /api/running
- Description: Returns currently active trades.
- Authentication: Not applicable.
- Response: JSON object containing an array of active trades.
  - Each item includes coin, delta_side, coinswitch_side, notional_value, leverage, entry_time, time_remaining_seconds, current_pnl.
- Example response shape:
  - {
    "trades": [
      {
        "coin": "BTCUSDT",
        "delta_side": "long",
        "coinswitch_side": "short",
        "notional_value": 1000.0,
        "leverage": 10,
        "entry_time": "2025-01-01T00:00:00Z",
        "time_remaining_seconds": 300,
        "current_pnl": 10.0
      }
    ]
  }

**Section sources**
- [routes.py:67-71](file://backend/app/api/routes.py#L67-L71)
- [state.py:189-203](file://backend/app/bot/state.py#L189-L203)

#### GET /api/status
- Description: Returns current bot operational status.
- Authentication: Not applicable.
- Response: BotStatusResponse.
  - Fields: status ("stopped", "running", "paused"), last_error, uptime_seconds.
- Example response shape:
  - {
    "status": "running",
    "last_error": null,
    "uptime_seconds": 1200
  }

**Section sources**
- [routes.py:77-81](file://backend/app/api/routes.py#L77-L81)
- [schemas.py:53-58](file://backend/app/schemas.py#L53-L58)
- [state.py:171-177](file://backend/app/bot/state.py#L171-L177)

#### POST /api/bot/start
- Description: Starts the trading bot.
- Authentication: Not applicable.
- Response: BotActionResponse.
  - Fields: success (boolean), message (string), new_status (string).
- Typical outcomes:
  - success=true, message="Bot started successfully", new_status="running".
  - success=false, message="Bot engine not initialized", new_status="error".

**Section sources**
- [routes.py:87-103](file://backend/app/api/routes.py#L87-L103)
- [engine.py:65-78](file://backend/app/bot/engine.py#L65-L78)
- [state.py:85-90](file://backend/app/bot/state.py#L85-L90)
- [schemas.py:60-65](file://backend/app/schemas.py#L60-L65)

#### POST /api/bot/pause
- Description: Pauses the trading bot.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Typical outcomes:
  - success=true, message="Bot paused", new_status="paused".
  - success=false, message="Bot is not running", new_status="running/stopped/error".

**Section sources**
- [routes.py:106-122](file://backend/app/api/routes.py#L106-L122)
- [engine.py:79-84](file://backend/app/bot/engine.py#L79-L84)
- [state.py:92-95](file://backend/app/bot/state.py#L92-L95)

#### POST /api/bot/resume
- Description: Resumes a paused trading bot.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Typical outcomes:
  - success=true, message="Bot resumed", new_status="running".
  - success=false, message="Bot is not paused", new_status="running/stopped/error".

**Section sources**
- [routes.py:125-141](file://backend/app/api/routes.py#L125-L141)
- [engine.py:85-89](file://backend/app/bot/engine.py#L85-L89)
- [state.py:97-100](file://backend/app/bot/state.py#L97-L100)

#### POST /api/bot/emergency-close
- Description: Emergency closes all positions on both exchanges and clears active trades.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Typical outcomes:
  - success=true/false, message with details, new_status reflects current state.

**Section sources**
- [routes.py:144-157](file://backend/app/api/routes.py#L144-L157)
- [engine.py:104-120](file://backend/app/bot/engine.py#L104-L120)
- [state.py:128-142](file://backend/app/bot/state.py#L128-L142)

#### POST /api/bot/stop
- Description: Stops the trading bot completely.
- Authentication: Not applicable.
- Response: BotActionResponse.
- Typical outcomes:
  - success=true, message="Bot stopped", new_status="stopped".

**Section sources**
- [routes.py:160-171](file://backend/app/api/routes.py#L160-L171)
- [engine.py:91-102](file://backend/app/bot/engine.py#L91-L102)
- [state.py:102-106](file://backend/app/bot/state.py#L102-L106)

### WebSocket Endpoint

#### WebSocket /api/ws
- Description: Real-time stream of portfolio, status, running trades, and recent trades. Sends an initial state upon connection and then streams updates.
- Message types:
  - "portfolio": data contains portfolio snapshot.
  - "status": data contains bot status.
  - "running_trade": data contains the latest active trade.
  - "trades": data contains last N completed trades.
  - "ping": keepalive heartbeat.
- Connection handling:
  - Accepts the WebSocket on connect.
  - Sends initial state: portfolio, status, recent trades, and optionally the latest running trade.
  - Streams updates from the state broadcast queue.
  - Sends "ping" heartbeats when no update is available within a timeout.
  - On disconnect or errors, cleans up the subscription.

```mermaid
sequenceDiagram
participant Client as "Dashboard Client"
participant WS as "WebSocket Handler<br/>routes.py"
participant State as "BotState<br/>state.py"
participant Engine as "BotEngine<br/>engine.py"
Client->>WS : "Connect /api/ws"
WS->>State : "subscribe_ws()"
State-->>WS : "Queue"
WS-->>Client : "Accept"
WS-->>Client : "Initial 'portfolio'"
WS-->>Client : "Initial 'status'"
WS-->>Client : "Initial 'trades'"
alt "Has active trade"
WS-->>Client : "Initial 'running_trade'"
end
loop "Loop"
Engine->>State : "broadcast_ws(...)"
State-->>WS : "Push to queue"
WS-->>Client : "Send message"
opt "Timeout"
WS-->>Client : "'ping'"
end
end
Client-->>WS : "Disconnect"
WS->>State : "unsubscribe_ws(queue)"
```

**Diagram sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)

**Section sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)
- [types.ts:47-51](file://frontend/src/types.ts#L47-L51)

### Data Models and Schemas

```mermaid
classDiagram
class PortfolioResponse {
+float delta_balance
+float coinswitch_balance
+float combined_value
+float current_pnl
+float today_profit
}
class TradeResponse {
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
+string status
}
class RunningTradeResponse {
+string coin
+string delta_side
+string coinswitch_side
+float notional_value
+int leverage
+int time_remaining_seconds
+float current_pnl
+datetime entry_time
}
class BotStatusResponse {
+string status
+string last_error
+int uptime_seconds
}
class BotActionResponse {
+bool success
+string message
+string new_status
}
class WSMessage {
+string type
+dict data
}
```

**Diagram sources**
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)

**Section sources**
- [schemas.py:9-71](file://backend/app/schemas.py#L9-L71)

### Exchange Interface and Strategy Integration
- Exchange Interface: Defines the contract for exchange adapters (balances, prices, funding rates, orders, positions).
- Strategy: Coordinates scanning, validation, simultaneous entry/exit, and PnL calculation.
- Funding Monitor: Determines entry/exit windows based on funding schedules.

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
class ArbitrageStrategy {
+scan_opportunities() list
+execute_entry(symbol, params) dict
+execute_exit(symbol) dict
+get_active_trades() dict
+has_active_trade(symbol) bool
}
class FundingMonitor {
+should_enter(symbol) tuple
+should_exit(symbol) tuple
+get_time_to_funding(symbol) int
+get_time_since_funding(symbol) int
}
BaseExchange <|-- DeltaExchange
BaseExchange <|-- CoinSwitchMock
ArbitrageStrategy --> BaseExchange : "uses"
FundingMonitor --> BaseExchange : "uses"
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)

## Dependency Analysis
- REST endpoints depend on bot state for runtime data and on the database for historical trade queries.
- Bot engine depends on exchange adapters, funding monitor, risk manager, and strategy components.
- WebSocket handler depends on bot state for subscriptions and broadcasting.
- Frontend WebSocket hook depends on the WebSocket endpoint and message types.

```mermaid
graph TB
Routes["routes.py"] --> State["state.py"]
Routes --> Schemas["schemas.py"]
Routes --> Models["models.py"]
Engine["engine.py"] --> State
Engine --> Strategy["arbitrage.py"]
Engine --> Funding["funding_monitor.py"]
Engine --> Exchanges["base.py"]
Engine --> Telegram["telegram.py"]
FrontWS["useWebSocket.ts"] --> Routes
Types["types.ts"] --> FrontWS
```

**Diagram sources**
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)
- [types.ts:47-51](file://frontend/src/types.ts#L47-L51)

**Section sources**
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)

## Performance Considerations
- WebSocket throughput: The WebSocket handler maintains a bounded queue per subscriber and cleans up stalled subscribers. Clients should handle ping messages and reconnect on disconnect.
- Database queries: Trade history retrieval is limited by a configurable limit and ordered by exit time to minimize latency.
- Bot loop cadence: The engine sleeps between scan cycles, reducing CPU usage during idle periods.
- Exchange calls: Simultaneous order placement uses concurrent calls to reduce latency; partial fill handling ensures robustness.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health checks:
  - Root endpoint: GET / returns basic service metadata.
  - Health endpoint: GET /health returns health status and bot engine presence.
- WebSocket connectivity:
  - The frontend hook automatically reconnects after disconnection and logs events.
  - The backend sends periodic "ping" messages to maintain liveness.
- Bot control failures:
  - Start/pause/resume/stop/emergency-close return explicit success flags and messages. Inspect new_status and last_error from /api/status for diagnostics.
- Database persistence:
  - Trade entries and exits are persisted; verify database connectivity and migrations if trade history appears stale.

**Section sources**
- [main.py:73-89](file://backend/app/main.py#L73-L89)
- [routes.py:87-171](file://backend/app/api/routes.py#L87-L171)
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [state.py:171-177](file://backend/app/bot/state.py#L171-L177)

## Conclusion
The API provides a clear set of REST endpoints for portfolio, trade history, running trades, status, and bot controls, complemented by a real-time WebSocket stream for live updates. The design emphasizes simplicity, reliability, and observability, with explicit responses and straightforward error reporting. Integrators should use the WebSocket for live dashboards and REST for explicit reads, following the documented schemas and message formats.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Versioning
- API version is exposed in the FastAPI app metadata.

**Section sources**
- [main.py:52-58](file://backend/app/main.py#L52-L58)

### Security and Access Control
- No authentication or authorization middleware is configured for REST endpoints in the provided code.
- CORS is enabled broadly; restrict origins in production deployments.

**Section sources**
- [main.py:60-67](file://backend/app/main.py#L60-L67)

### Rate Limiting
- No built-in rate limiting is present in the provided code. Consider adding middleware or external controls in production.

[No sources needed since this section provides general guidance]

### Environment Configuration
- Backend host/port, exchange credentials, database URL, and trading parameters are managed via environment settings.

**Section sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [docker-compose.yml:9-17](file://docker-compose.yml#L9-L17)

### Client Implementation Guidelines
- Use the WebSocket endpoint for live dashboards with automatic reconnection logic.
- Poll REST endpoints for explicit reads; cache responses on the client to reduce load.
- Respect message types and handle "ping" heartbeats to avoid false disconnects.

**Section sources**
- [useWebSocket.ts:8-63](file://frontend/src/hooks/useWebSocket.ts#L8-L63)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)