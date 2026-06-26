# Dashboard Architecture

<cite>
**Referenced Files in This Document**
- [App.tsx](file://frontend/src/App.tsx)
- [main.tsx](file://frontend/src/main.tsx)
- [types.ts](file://frontend/src/types.ts)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [Portfolio.tsx](file://frontend/src/components/Portfolio.tsx)
- [TradeHistory.tsx](file://frontend/src/components/TradeHistory.tsx)
- [RunningTrade.tsx](file://frontend/src/components/RunningTrade.tsx)
- [ControlPanel.tsx](file://frontend/src/components/ControlPanel.tsx)
- [index.css](file://frontend/src/index.css)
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

## Introduction
This document explains the React dashboard architecture for a crypto arbitrage bot. It covers the component hierarchy, centralized state management using useReducer, real-time data flow via WebSocket, REST API integration, and error handling strategies. The App component acts as the central state coordinator, orchestrating data initialization, WebSocket updates, and bot control actions.

## Project Structure
The frontend is a React application bootstrapped with Vite and styled with Tailwind CSS. The backend is a FastAPI server exposing REST endpoints and a WebSocket stream for live updates.

```mermaid
graph TB
subgraph "Frontend"
A["main.tsx<br/>Mounts App"]
B["App.tsx<br/>Central state & orchestration"]
C["hooks/useWebSocket.ts<br/>WebSocket integration"]
D["components/*<br/>UI components"]
E["types.ts<br/>Shared TS types"]
F["index.css<br/>Tailwind styles"]
end
subgraph "Backend"
G["main.py<br/>FastAPI app & lifespan"]
H["api/routes.py<br/>REST + WebSocket endpoints"]
end
A --> B
B --> C
B --> D
B --> E
D --> E
C --> H
B --> H
G --> H
```

**Diagram sources**
- [main.tsx:1-11](file://frontend/src/main.tsx#L1-L11)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [RunningTrade.tsx:1-79](file://frontend/src/components/RunningTrade.tsx#L1-L79)
- [ControlPanel.tsx:1-90](file://frontend/src/components/ControlPanel.tsx#L1-L90)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)

**Section sources**
- [main.tsx:1-11](file://frontend/src/main.tsx#L1-L11)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [RunningTrade.tsx:1-79](file://frontend/src/components/RunningTrade.tsx#L1-L79)
- [ControlPanel.tsx:1-90](file://frontend/src/components/ControlPanel.tsx#L1-L90)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)
- [main.py:1-100](file://backend/app/main.py#L1-L100)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)

## Core Components
- App: Central state coordinator using useReducer, orchestrates REST initialization and WebSocket updates, exposes bot control handlers.
- useWebSocket: Custom hook managing WebSocket lifecycle, automatic reconnection, and message buffering.
- Components: Portfolio, TradeHistory, RunningTrade, ControlPanel receive props from App state and render UI.
- Types: Shared TypeScript interfaces for portfolio, trades, running trade, bot status, and WebSocket message shape.

Key responsibilities:
- State model: portfolio, trades, runningTrade, status.
- Actions: SET_PORTFOLIO, SET_TRADES, SET_RUNNING_TRADE, SET_STATUS.
- Initialization: REST fetch on mount with periodic retry; WebSocket-driven updates thereafter.
- Real-time: WebSocket messages update state; UI components re-render automatically.

**Section sources**
- [App.tsx:13-56](file://frontend/src/App.tsx#L13-L56)
- [App.tsx:37-56](file://frontend/src/App.tsx#L37-L56)
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)
- [types.ts:3-51](file://frontend/src/types.ts#L3-L51)

## Architecture Overview
The dashboard follows a unidirectional data flow:
- REST endpoints initialize state on first load.
- WebSocket continuously streams updates; App reducers apply changes.
- Components are pure presentational and rely on props from App state.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant App as "App.tsx"
participant REST as "REST API"
participant WS as "WebSocket"
participant Comp as "Components"
Browser->>App : Mount React app
App->>REST : GET /api/portfolio, /api/trades, /api/status, /api/running
REST-->>App : Initial data
App->>App : Dispatch SET_* actions
App->>Comp : Render with props
App->>WS : Connect ws : //localhost : 8000/api/ws
WS-->>App : Messages {type, data}
App->>App : Dispatch SET_* actions
App->>Comp : Re-render with updated props
```

**Diagram sources**
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)
- [App.tsx:62-83](file://frontend/src/App.tsx#L62-L83)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

## Detailed Component Analysis

### App Component
- Central state: useReducer manages portfolio, trades, runningTrade, status.
- WebSocket integration: useWebSocket returns connected flag and recent messages; App processes messages and dispatches actions.
- REST initialization: useEffect fetches initial data via Promise.all; retries every 15 seconds until successful.
- Bot controls: start, pause, resume, emergency close; each calls REST endpoints.

```mermaid
flowchart TD
Start([Mount App]) --> InitFetch["Fetch initial REST data"]
InitFetch --> RESTOK{"REST OK?"}
RESTOK --> |Yes| ApplyInit["Dispatch SET_* actions"]
RESTOK --> |No| WaitWS["Log and wait for WS"]
ApplyInit --> Render["Render components with props"]
WaitWS --> Render
Render --> WSMsg["Receive WS message"]
WSMsg --> SwitchType{"Message type?"}
SwitchType --> |portfolio| SetPort["Dispatch SET_PORTFOLIO"]
SwitchType --> |trades| SetTrades["Dispatch SET_TRADES"]
SwitchType --> |running_trade| SetRT["Dispatch SET_RUNNING_TRADE"]
SwitchType --> |status| SetStatus["Dispatch SET_STATUS"]
SetPort --> Render
SetTrades --> Render
SetRT --> Render
SetStatus --> Render
```

**Diagram sources**
- [App.tsx:58-125](file://frontend/src/App.tsx#L58-L125)
- [App.tsx:62-83](file://frontend/src/App.tsx#L62-L83)
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)

**Section sources**
- [App.tsx:58-125](file://frontend/src/App.tsx#L58-L125)
- [App.tsx:13-56](file://frontend/src/App.tsx#L13-L56)
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)

### useWebSocket Hook
- Creates and manages a WebSocket connection with automatic reconnect on close.
- Maintains a small buffer of recent messages (last 50) excluding ping messages.
- Exposes connected status and messages to consumers.

```mermaid
sequenceDiagram
participant Hook as "useWebSocket"
participant WS as "WebSocket"
participant App as "App.tsx"
Hook->>WS : new WebSocket(url)
WS-->>Hook : onopen -> setConnected(true)
WS-->>Hook : onmessage -> parse JSON -> push to messages
WS-->>Hook : onclose -> schedule reconnect
WS-->>Hook : onerror -> close(ws)
Hook-->>App : {connected, messages}
```

**Diagram sources**
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [useWebSocket.ts:53-59](file://frontend/src/hooks/useWebSocket.ts#L53-L59)

**Section sources**
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)

### Components Composition
- Portfolio: renders balances and PnL from state.
- TradeHistory: lists recent closed trades with formatted timestamps.
- RunningTrade: displays active trade with countdown timer synchronized to state.
- ControlPanel: shows bot status, uptime, connectivity, and control buttons.

```mermaid
graph TB
App["App.tsx<br/>State + Effects"]
Port["Portfolio.tsx"]
Hist["TradeHistory.tsx"]
Run["RunningTrade.tsx"]
Ctrl["ControlPanel.tsx"]
App --> Port
App --> Hist
App --> Run
App --> Ctrl
```

**Diagram sources**
- [App.tsx:150-175](file://frontend/src/App.tsx#L150-L175)
- [Portfolio.tsx:7-45](file://frontend/src/components/Portfolio.tsx#L7-L45)
- [TradeHistory.tsx:7-61](file://frontend/src/components/TradeHistory.tsx#L7-L61)
- [RunningTrade.tsx:8-78](file://frontend/src/components/RunningTrade.tsx#L8-L78)
- [ControlPanel.tsx:12-89](file://frontend/src/components/ControlPanel.tsx#L12-L89)

**Section sources**
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [RunningTrade.tsx:1-79](file://frontend/src/components/RunningTrade.tsx#L1-L79)
- [ControlPanel.tsx:1-90](file://frontend/src/components/ControlPanel.tsx#L1-L90)

### Backend Integration
- REST endpoints: /api/portfolio, /api/trades, /api/status, /api/running, and bot control endpoints.
- WebSocket endpoint: /api/ws streams portfolio, status, trades, and running_trade updates; sends keepalive ping periodically.
- FastAPI lifespan initializes database and bot engine; CORS enabled for development.

```mermaid
sequenceDiagram
participant Front as "Frontend"
participant REST as "FastAPI REST"
participant WS as "FastAPI WebSocket"
participant Engine as "Bot Engine"
Front->>REST : GET /api/portfolio, /api/trades, /api/status, /api/running
REST-->>Front : JSON payload
Front->>WS : Connect ws : //localhost : 8000/api/ws
WS-->>Front : Initial state (portfolio, status, trades, running_trade)
Engine-->>WS : Queue updates
WS-->>Front : Stream {type, data} messages
```

**Diagram sources**
- [routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [main.py:28-50](file://backend/app/main.py#L28-L50)

**Section sources**
- [routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [main.py:28-50](file://backend/app/main.py#L28-L50)

## Dependency Analysis
- App depends on:
  - useWebSocket for real-time updates.
  - axios for REST calls.
  - Components for rendering.
- Components depend on shared types and props from App.
- Backend routes depend on bot state and engine; WebSocket uses a queue for streaming.

```mermaid
graph LR
App["App.tsx"]
WS["useWebSocket.ts"]
REST["REST API"]
WSProto["WebSocket Protocol"]
Comp["Components"]
Types["types.ts"]
BE["backend routes.py"]
Main["backend main.py"]
App --> WS
App --> REST
App --> Comp
Comp --> Types
WS --> WSProto
WSProto --> BE
REST --> BE
BE --> Main
```

**Diagram sources**
- [App.tsx:1-11](file://frontend/src/App.tsx#L1-L11)
- [useWebSocket.ts:1-2](file://frontend/src/hooks/useWebSocket.ts#L1-L2)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [main.py:1-100](file://backend/app/main.py#L1-L100)

**Section sources**
- [App.tsx:1-11](file://frontend/src/App.tsx#L1-L11)
- [useWebSocket.ts:1-2](file://frontend/src/hooks/useWebSocket.ts#L1-L2)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [main.py:1-100](file://backend/app/main.py#L1-L100)

## Performance Considerations
- WebSocket message buffer: limits memory by keeping only the last N messages and excludes ping messages.
- Periodic REST fetch: reduces pressure on backend during initial load; once WebSocket is established, REST polling becomes redundant but serves as a fallback.
- Component rendering: components are lightweight and rely on props; minimal re-renders occur when state updates.
- Countdown timer: RunningTrade maintains a local timer synchronized with WebSocket updates to avoid unnecessary re-renders.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common scenarios and strategies:
- Backend unreachable on initial load:
  - App logs a message and continues to poll via REST; WebSocket connection attempts auto-reconnect.
- WebSocket disconnects:
  - useWebSocket schedules a reconnect after a delay; connected status toggles to false until re-established.
- Bot control failures:
  - REST calls are wrapped in try/catch; errors are logged; UI remains responsive.
- Data staleness:
  - REST polling ensures eventual consistency; WebSocket updates take precedence when available.

**Section sources**
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)
- [useWebSocket.ts:34-50](file://frontend/src/hooks/useWebSocket.ts#L34-L50)
- [App.tsx:111-124](file://frontend/src/App.tsx#L111-L124)

## Conclusion
The dashboard architecture centers around a single source of truth managed by App’s useReducer, with REST and WebSocket providing complementary data sources. The design favors resilience: REST initialization plus WebSocket streaming, with automatic reconnection and fallback behavior. Components remain decoupled through props, enabling straightforward testing and maintenance.