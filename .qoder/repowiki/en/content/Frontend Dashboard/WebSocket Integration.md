# WebSocket Integration

<cite>
**Referenced Files in This Document**
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [types.ts](file://frontend/src/types.ts)
- [App.tsx](file://frontend/src/App.tsx)
- [routes.py](file://backend/app/api/routes.py)
- [state.py](file://backend/app/bot/state.py)
- [engine.py](file://backend/app/bot/engine.py)
- [main.py](file://backend/app/main.py)
- [Portfolio.tsx](file://frontend/src/components/Portfolio.tsx)
- [RunningTrade.tsx](file://frontend/src/components/RunningTrade.tsx)
- [TradeHistory.tsx](file://frontend/src/components/TradeHistory.tsx)
- [ControlPanel.tsx](file://frontend/src/components/ControlPanel.tsx)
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
This document explains the WebSocket integration used by the frontend dashboard to receive live updates from the backend trading bot. It covers the custom React hook that manages the WebSocket connection, the message types and parsing logic, the backend streaming pipeline, and the frontend rendering and state synchronization. It also documents connection lifecycle, reconnection strategies, error handling, heartbeat mechanisms, and graceful degradation when the WebSocket is unavailable.

## Project Structure
The WebSocket integration spans the frontend and backend:

- Frontend
  - Custom hook for WebSocket management
  - TypeScript interfaces for message types and component props
  - Dashboard components that render real-time data
- Backend
  - WebSocket endpoint that streams portfolio, status, running trade, and trade history updates
  - Bot state manager that broadcasts updates to subscribed clients
  - Bot engine that periodically publishes state changes

```mermaid
graph TB
subgraph "Frontend"
Hook["useWebSocket hook<br/>frontend/src/hooks/useWebSocket.ts"]
Types["Types & Interfaces<br/>frontend/src/types.ts"]
App["Dashboard App<br/>frontend/src/App.tsx"]
Portfolio["Portfolio Component<br/>frontend/src/components/Portfolio.tsx"]
RunningTrade["RunningTrade Component<br/>frontend/src/components/RunningTrade.tsx"]
TradeHistory["TradeHistory Component<br/>frontend/src/components/TradeHistory.tsx"]
ControlPanel["ControlPanel Component<br/>frontend/src/components/ControlPanel.tsx"]
end
subgraph "Backend"
Routes["WebSocket Endpoint<br/>backend/app/api/routes.py"]
State["Bot State Manager<br/>backend/app/bot/state.py"]
Engine["Bot Engine Loop<br/>backend/app/bot/engine.py"]
Main["FastAPI App<br/>backend/app/main.py"]
end
Hook --> App
Types --> App
App --> Portfolio
App --> RunningTrade
App --> TradeHistory
App --> ControlPanel
App --> Routes
Routes --> State
Engine --> State
Main --> Routes
```

**Diagram sources**
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [main.py:28-100](file://backend/app/main.py#L28-L100)

**Section sources**
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [main.py:28-100](file://backend/app/main.py#L28-L100)

## Core Components
- Custom WebSocket Hook
  - Establishes a WebSocket connection to the configured URL
  - Handles onopen, onmessage, onclose, onerror events
  - Implements automatic reconnection with a fixed delay
  - Maintains connection state and a capped message buffer
- Message Types and Parsing
  - Supports portfolio, trades, running_trade, status, ping, and error
  - Parses incoming JSON messages and filters out ping keepalive messages
  - Stores the most recent messages for downstream consumption
- Backend Streaming Pipeline
  - Accepts WebSocket connections and sends initial state
  - Streams updates from a broadcast queue to connected clients
  - Sends periodic ping keepalive messages when idle
- Frontend State Synchronization
  - Uses a reducer to update local state from WebSocket messages
  - Falls back to REST polling until WebSocket delivers initial data
  - Renders components with real-time updates

**Section sources**
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)
- [types.ts:47-51](file://frontend/src/types.ts#L47-L51)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)
- [App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)

## Architecture Overview
The WebSocket integration follows a publish-subscribe pattern:
- The backend maintains a list of WebSocket queues for subscribers
- The bot engine periodically broadcasts state updates to all queues
- The WebSocket endpoint reads from the queue and sends JSON messages to clients
- The frontend receives messages and updates its internal state

```mermaid
sequenceDiagram
participant FE as "Frontend App<br/>App.tsx"
participant Hook as "useWebSocket Hook<br/>useWebSocket.ts"
participant WS as "WebSocket Endpoint<br/>routes.py"
participant State as "Bot State<br/>state.py"
participant Eng as "Bot Engine<br/>engine.py"
FE->>Hook : "Initialize with WS_URL"
Hook->>WS : "Open WebSocket connection"
WS-->>Hook : "Accept connection"
WS->>WS : "Send initial state (portfolio, status, trades)"
Eng->>State : "Update state"
State-->>WS : "Broadcast queued updates"
WS-->>Hook : "Send JSON messages (portfolio, status, running_trade, trades)"
Hook-->>FE : "Expose connected flag and messages"
FE->>FE : "Dispatch actions to reducer"
FE->>FE : "Render components with latest data"
```

**Diagram sources**
- [App.tsx:58-83](file://frontend/src/App.tsx#L58-L83)
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)

## Detailed Component Analysis

### Custom useWebSocket Hook
The hook encapsulates connection management, message buffering, and reconnection logic:
- Connection lifecycle
  - Creates a new WebSocket on mount and on reconnect attempts
  - Sets connected flag on successful open
  - Clears pending reconnect timers and closes the socket during cleanup
- Message processing
  - Parses JSON payloads and filters out ping keepalive messages
  - Maintains a capped buffer of the most recent messages
- Reconnection strategy
  - Schedules a reconnect after a fixed delay on close or connection failure
- URL configuration
  - Receives the WebSocket URL as a parameter

```mermaid
flowchart TD
Start(["Hook Mount"]) --> Connect["Call connect()"]
Connect --> TryNew["Try create WebSocket(url)"]
TryNew --> OnOpen{"onopen?"}
OnOpen --> |Yes| SetConnected["Set connected=true"]
OnOpen --> |No| HandleError["Log error and schedule reconnect"]
SetConnected --> OnMessage["onmessage"]
OnMessage --> ParseMsg["Parse JSON payload"]
ParseMsg --> FilterPing{"type === 'ping'?"}
FilterPing --> |Yes| Ignore["Ignore message"]
FilterPing --> |No| BufferMsg["Append to messages buffer (capped)"]
BufferMsg --> OnClose["onclose"]
OnClose --> SetDisconnected["Set connected=false"]
SetDisconnected --> Reconnect["setTimeout(connect, delay)"]
HandleError --> Reconnect
Cleanup["Effect cleanup"] --> ClearTimer["Clear reconnect timer"]
Cleanup --> CloseSocket["Close WebSocket if open"]
```

**Diagram sources**
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [useWebSocket.ts:53-59](file://frontend/src/hooks/useWebSocket.ts#L53-L59)

**Section sources**
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)

### Backend WebSocket Endpoint and Streaming
The endpoint accepts WebSocket connections, sends initial state, and streams updates:
- Initial state delivery
  - Sends portfolio, status, recent trades, and optionally the current running trade
- Streaming loop
  - Reads from the subscription queue with a timeout
  - On timeout, sends a ping keepalive to maintain the connection
- Subscription management
  - Subscribes new clients and unsubscribes on disconnect
- Heartbeat mechanism
  - Periodic ping messages prevent idle timeouts and detect disconnections

```mermaid
sequenceDiagram
participant Client as "Frontend Client"
participant WS as "WebSocket Endpoint"
participant State as "Bot State Queue"
WS->>WS : "Accept WebSocket"
WS->>Client : "Send initial portfolio"
WS->>Client : "Send initial status"
WS->>Client : "Send recent trades"
WS->>Client : "Send current running_trade (if exists)"
loop "Streaming Updates"
WS->>State : "queue.get(timeout)"
alt "Message available"
State-->>WS : "Message"
WS->>Client : "send_json(message)"
else "Timeout"
WS->>Client : "send_json({type : 'ping'})"
end
end
WS->>State : "unsubscribe_ws(queue)"
```

**Diagram sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

**Section sources**
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

### Message Types and Parsing
The frontend recognizes the following message types:
- portfolio: carries portfolio metrics
- trades: carries a list of recent completed trades
- running_trade: carries details of the current active trade
- status: carries bot operational status and uptime
- ping: keepalive message sent by the server when idle
- error: reserved for error conditions (not emitted by current backend)

The frontend parses messages and updates the reducer state accordingly. Ping messages are filtered out to avoid noisy state updates.

```mermaid
flowchart TD
Receive["Receive message"] --> Parse["JSON.parse(event.data)"]
Parse --> TypeCheck{"type"}
TypeCheck --> |portfolio| DispatchPort["dispatch SET_PORTFOLIO"]
TypeCheck --> |trades| CheckTrades{"msg.data.trades?"}
CheckTrades --> |Yes| DispatchTrades["dispatch SET_TRADES"]
CheckTrades --> |No| SkipTrades["Skip update"]
TypeCheck --> |running_trade| DispatchRT["dispatch SET_RUNNING_TRADE"]
TypeCheck --> |status| DispatchStatus["dispatch SET_STATUS"]
TypeCheck --> |ping| SkipPing["Ignore (no UI update)"]
TypeCheck --> |error| LogError["Log error"]
```

**Diagram sources**
- [types.ts:47-51](file://frontend/src/types.ts#L47-L51)
- [App.tsx:63-83](file://frontend/src/App.tsx#L63-L83)
- [useWebSocket.ts:23-32](file://frontend/src/hooks/useWebSocket.ts#L23-L32)

**Section sources**
- [types.ts:47-51](file://frontend/src/types.ts#L47-L51)
- [App.tsx:63-83](file://frontend/src/App.tsx#L63-L83)
- [useWebSocket.ts:23-32](file://frontend/src/hooks/useWebSocket.ts#L23-L32)

### Frontend State Synchronization and Component Communication
The dashboard uses a reducer to manage state synchronized from WebSocket messages:
- Initial REST fallback
  - On mount, the app fetches initial data via REST endpoints
  - Polls periodically until WebSocket delivers the first message
- Real-time updates
  - On each new message, the app dispatches appropriate actions
  - Components render based on the latest state
- Component responsibilities
  - Portfolio displays balances and PnL
  - RunningTrade shows active trade details and a countdown
  - TradeHistory lists recent completed trades
  - ControlPanel reflects bot status and allows control actions

```mermaid
sequenceDiagram
participant App as "App.tsx"
participant Reducer as "useReducer"
participant WS as "useWebSocket"
participant Comp as "Components"
App->>WS : "Connect with WS_URL"
App->>App : "REST fetch initial data"
WS-->>App : "messages array"
App->>Reducer : "dispatch based on last message.type"
Reducer-->>Comp : "props updated"
Comp-->>Comp : "render with latest data"
```

**Diagram sources**
- [App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [RunningTrade.tsx:1-79](file://frontend/src/components/RunningTrade.tsx#L1-L79)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [ControlPanel.tsx:1-90](file://frontend/src/components/ControlPanel.tsx#L1-L90)

**Section sources**
- [App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [RunningTrade.tsx:1-79](file://frontend/src/components/RunningTrade.tsx#L1-L79)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [ControlPanel.tsx:1-90](file://frontend/src/components/ControlPanel.tsx#L1-L90)

### Backend Broadcasting and Engine Integration
The bot engine periodically broadcasts state updates:
- Portfolio and status are always broadcast
- Running trade is broadcast if present
- Recent trades are broadcast if available
- The broadcast method queues messages for all subscribers and cleans up dead queues

```mermaid
classDiagram
class BotEngine {
+start()
+pause()
+resume()
+stop()
+emergency_close()
-_main_loop()
-_broadcast_state()
}
class BotState {
+subscribe_ws()
+unsubscribe_ws()
+broadcast_ws(type, data)
+get_portfolio_dict()
+get_status_dict()
+get_active_trades_list()
+get_last_trades(count)
}
BotEngine --> BotState : "updates and broadcasts"
```

**Diagram sources**
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)

**Section sources**
- [engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

## Dependency Analysis
The WebSocket integration depends on:
- Frontend hook depending on React’s lifecycle and browser WebSocket API
- Frontend App depending on the hook and REST fallback
- Backend WebSocket endpoint depending on bot state subscriptions
- Backend engine depending on bot state for updates

```mermaid
graph LR
FE_Hook["useWebSocket.ts"] --> FE_App["App.tsx"]
FE_Types["types.ts"] --> FE_App
FE_App --> FE_Components["Components"]
BE_Routes["routes.py"] --> BE_State["state.py"]
BE_Engine["engine.py"] --> BE_State
BE_Main["main.py"] --> BE_Routes
```

**Diagram sources**
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [main.py:28-100](file://backend/app/main.py#L28-L100)

**Section sources**
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [main.py:28-100](file://backend/app/main.py#L28-L100)

## Performance Considerations
- Message buffer sizing
  - The frontend limits buffered messages to a capped length to prevent memory growth
- Keepalive overhead
  - Backend sends ping messages on timeout to keep the connection alive; ensure clients ignore these to avoid unnecessary renders
- Broadcast efficiency
  - The backend queues messages per subscriber; a bounded queue prevents unbounded memory usage
- Reconnection backoff
  - Fixed delay reconnection avoids thrashing; consider exponential backoff for production deployments

## Troubleshooting Guide
Common issues and resolutions:
- Connection fails on startup
  - The hook logs connection failures and schedules a reconnect; verify backend availability and network connectivity
- Frequent reconnection loops
  - Check for persistent errors or firewall restrictions blocking the WebSocket
- No real-time updates
  - Confirm the backend is broadcasting state updates and the frontend is parsing messages correctly
- Graceful degradation
  - Until the first WebSocket message arrives, the app polls REST endpoints to populate initial state
- Error handling
  - The hook logs errors and closes the socket; inspect browser console for error details

**Section sources**
- [useWebSocket.ts:41-50](file://frontend/src/hooks/useWebSocket.ts#L41-L50)
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)

## Conclusion
The WebSocket integration provides a robust, real-time dashboard experience by combining a custom React hook for connection management, a publish-subscribe backend pipeline, and a reducer-driven frontend state model. The system supports essential message types, handles reconnection and keepalive, and degrades gracefully when the WebSocket is unavailable. The modular design enables straightforward extension to additional message types and components.