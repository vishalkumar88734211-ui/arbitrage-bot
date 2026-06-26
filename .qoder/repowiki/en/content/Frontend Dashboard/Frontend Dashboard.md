# Frontend Dashboard

<cite>
**Referenced Files in This Document**
- [App.tsx](file://frontend/src/App.tsx)
- [main.tsx](file://frontend/src/main.tsx)
- [types.ts](file://frontend/src/types.ts)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [Portfolio.tsx](file://frontend/src/components/Portfolio.tsx)
- [ControlPanel.tsx](file://frontend/src/components/ControlPanel.tsx)
- [RunningTrade.tsx](file://frontend/src/components/RunningTrade.tsx)
- [TradeHistory.tsx](file://frontend/src/components/TradeHistory.tsx)
- [index.css](file://frontend/src/index.css)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [vite.config.ts](file://frontend/vite/vite.config.ts)
- [routes.py](file://backend/app/api/routes.py)
- [state.py](file://backend/app/bot/state.py)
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
This document describes the frontend dashboard for a React-based trading system. It covers the component architecture, state management patterns, real-time WebSocket integration, and the dashboard layout. It also explains TypeScript interfaces, prop management, component composition strategies, user interaction patterns, responsive design, and integration with backend APIs. The dashboard displays portfolio metrics, bot control actions, active trade monitoring, and historical trade records.

## Project Structure
The frontend is a Vite+React+TailwindCSS application with TypeScript. The main entry renders the root App component, which orchestrates state, WebSocket updates, and child components. Components are organized under src/components, shared types under src/types, and a custom WebSocket hook under src/hooks.

```mermaid
graph TB
subgraph "Frontend"
M["main.tsx"]
A["App.tsx"]
T["types.ts"]
H["hooks/useWebSocket.ts"]
C1["components/Portfolio.tsx"]
C2["components/ControlPanel.tsx"]
C3["components/RunningTrade.tsx"]
C4["components/TradeHistory.tsx"]
CSS["index.css"]
TW["tailwind.config.js"]
VC["vite.config.ts"]
end
subgraph "Backend"
R["backend/app/api/routes.py"]
S["backend/app/bot/state.py"]
end
M --> A
A --> H
A --> C1
A --> C2
A --> C3
A --> C4
A --> T
CSS --> TW
VC --> A
A -- "REST API calls" --> R
H -- "WebSocket" --> R
R -- "WebSocket broadcast" --> S
S -- "Queue updates" --> H
```

**Diagram sources**
- [main.tsx:1-11](file://frontend/src/main.tsx#L1-L11)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [ControlPanel.tsx:1-90](file://frontend/src/components/ControlPanel.tsx#L1-L90)
- [RunningTrade.tsx:1-79](file://frontend/src/components/RunningTrade.tsx#L1-L79)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)
- [tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)
- [vite.config.ts:1-20](file://frontend/vite/vite.config.ts#L1-L20)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)

**Section sources**
- [main.tsx:1-11](file://frontend/src/main.tsx#L1-L11)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [ControlPanel.tsx:1-90](file://frontend/src/components/ControlPanel.tsx#L1-L90)
- [RunningTrade.tsx:1-79](file://frontend/src/components/RunningTrade.tsx#L1-L79)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)
- [tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)
- [vite.config.ts:1-20](file://frontend/vite/vite.config.ts#L1-L20)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)

## Core Components
- App: Central orchestrator managing state via useReducer, initializing WebSocket, fetching initial data via REST, and rendering the grid layout with child components.
- Portfolio: Displays exchange balances, combined value, current P&L, and today’s profit.
- ControlPanel: Shows bot status, uptime, last error, and control buttons (start, pause, resume, emergency close).
- RunningTrade: Shows active trade details, countdown timer, sides, notional value, leverage, and current P&L.
- TradeHistory: Renders a scrollable table of recent closed trades with timestamps and profits.
- useWebSocket: Custom hook managing WebSocket lifecycle, reconnection, and message buffering.

Key TypeScript interfaces:
- Portfolio, Trade, RunningTrade, BotStatus, WSMessage define the shape of data exchanged between backend and frontend.

**Section sources**
- [App.tsx:13-56](file://frontend/src/App.tsx#L13-L56)
- [types.ts:3-50](file://frontend/src/types.ts#L3-L50)
- [Portfolio.tsx:3-5](file://frontend/src/components/Portfolio.tsx#L3-L5)
- [ControlPanel.tsx:3-10](file://frontend/src/components/ControlPanel.tsx#L3-L10)
- [RunningTrade.tsx:4-6](file://frontend/src/components/RunningTrade.tsx#L4-L6)
- [TradeHistory.tsx:3-5](file://frontend/src/components/TradeHistory.tsx#L3-L5)
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)

## Architecture Overview
The dashboard follows a unidirectional data flow:
- Backend FastAPI exposes REST endpoints and a WebSocket endpoint.
- The App component initializes a WebSocket connection and periodically fetches initial data via REST.
- WebSocket messages update the central state, which is passed down to child components as props.
- Child components render UI and trigger bot control actions via REST POST endpoints.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant App as "App.tsx"
participant Hook as "useWebSocket.ts"
participant API as "FastAPI routes.py"
participant State as "bot_state.py"
Browser->>App : Render App
App->>Hook : useWebSocket(WS_URL)
Hook->>API : Open WebSocket
API->>State : Subscribe queue
API-->>Hook : Initial portfolio/status/trades
API-->>Hook : Live running_trade updates
Hook-->>App : {connected, messages}
App->>App : Dispatch SET_* actions
App-->>Browser : Re-render child components with props
Browser->>API : POST /api/bot/start|pause|resume|emergency-close
API->>State : Update status/engine
API-->>Hook : Broadcast updates (portfolio/status/trades/running_trade)
Hook-->>App : New messages
App->>App : Dispatch SET_* actions
App-->>Browser : Updated UI
```

**Diagram sources**
- [App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

## Detailed Component Analysis

### App Component
Responsibilities:
- Central state management using useReducer with actions for portfolio, trades, running trade, and status.
- WebSocket integration via useWebSocket with automatic reconnect and message buffering.
- Initial data fetch via REST endpoints with periodic polling fallback.
- Bot control handlers invoking backend endpoints.

State model:
- State includes portfolio, trades array, running trade, and bot status.
- Reducer supports four actions to update state slices.

WebSocket handling:
- Processes incoming messages by type and dispatches appropriate actions.
- Maintains a capped message buffer to avoid memory growth.

REST integration:
- Fetches portfolio, trades, status, and running trade on mount and every 15 seconds.
- Handles errors gracefully when backend is unavailable.

Layout:
- Responsive three-column grid: left (portfolio + controls), middle (running trade), right (trade history).

**Section sources**
- [App.tsx:13-56](file://frontend/src/App.tsx#L13-L56)
- [App.tsx:63-83](file://frontend/src/App.tsx#L63-L83)
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)
- [App.tsx:111-124](file://frontend/src/App.tsx#L111-L124)
- [App.tsx:150-173](file://frontend/src/App.tsx#L150-L173)

### Portfolio Component
Props:
- portfolio: Portfolio interface containing balances and PnL metrics.

Rendering:
- Two-column grid layout for exchange balances and combined value/current PnL.
- Today’s profit shown in a separate card with positive/negative coloring.

Styling:
- Dark theme cards with Tailwind utilities for spacing and color accents.

**Section sources**
- [Portfolio.tsx:3-5](file://frontend/src/components/Portfolio.tsx#L3-L5)
- [Portfolio.tsx:11-42](file://frontend/src/components/Portfolio.tsx#L11-L42)

### ControlPanel Component
Props:
- status: BotStatus interface.
- connected: Boolean indicating WebSocket connectivity.
- onStart, onPause, onResume, onEmergencyClose: Callbacks invoked on button clicks.

Behavior:
- Displays status dot and label with color-coded states.
- Shows uptime formatted as hours/minutes/seconds.
- Shows last error banner if present.
- Buttons are conditionally enabled/disabled based on current status.
- Emergency close triggers a confirmation dialog before sending the request.

**Section sources**
- [ControlPanel.tsx:3-10](file://frontend/src/components/ControlPanel.tsx#L3-L10)
- [ControlPanel.tsx:20-25](file://frontend/src/components/ControlPanel.tsx#L20-L25)
- [ControlPanel.tsx:27-31](file://frontend/src/components/ControlPanel.tsx#L27-L31)
- [ControlPanel.tsx:58-86](file://frontend/src/components/ControlPanel.tsx#L58-L86)

### RunningTrade Component
Props:
- trade: RunningTrade or null.

Behavior:
- Initializes countdown from time_remaining_seconds and decrements every second.
- Formats remaining time as MM:SS.
- Displays exchange sides, notional value, leverage, countdown, and current P&L.
- Shows a placeholder message when no active trade exists.

**Section sources**
- [RunningTrade.tsx:4-6](file://frontend/src/components/RunningTrade.tsx#L4-L6)
- [RunningTrade.tsx:11-18](file://frontend/src/components/RunningTrade.tsx#L11-L18)
- [RunningTrade.tsx:20-24](file://frontend/src/components/RunningTrade.tsx#L20-L24)
- [RunningTrade.tsx:26-33](file://frontend/src/components/RunningTrade.tsx#L26-L33)

### TradeHistory Component
Props:
- trades: Array of Trade.

Rendering:
- Empty-state message when no trades exist.
- Scrollable table with columns for coin, entry time, exit time, and profit/loss.
- Profit/loss values are color-coded based on sign.

Formatting:
- Safely parses ISO timestamps and falls back to original value on error.

**Section sources**
- [TradeHistory.tsx:3-5](file://frontend/src/components/TradeHistory.tsx#L3-L5)
- [TradeHistory.tsx:8-15](file://frontend/src/components/TradeHistory.tsx#L8-L15)
- [TradeHistory.tsx:20-58](file://frontend/src/components/TradeHistory.tsx#L20-L58)

### useWebSocket Hook
Responsibilities:
- Establishes and manages a WebSocket connection.
- Automatically reconnects on disconnect with exponential backoff.
- Buffers recent messages (limited to last N) excluding ping keepalive.
- Exposes connected status and messages array to consumers.

Lifecycle:
- Creates connection on mount and cleans up on unmount.
- Parses JSON messages and handles parsing errors.

**Section sources**
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)

### TypeScript Interfaces and Prop Contracts
Interfaces:
- Portfolio: exchange balances, combined value, current PnL, today’s profit.
- Trade: identifiers, timestamps, prices, quantities, leverage, notional value, direction, funding, fees, net profit, status.
- RunningTrade: coin, sides, notional value, leverage, entry time, time remaining, current PnL.
- BotStatus: status enum, uptime, last error.
- WSMessage: message type discriminator and payload.

Prop contracts:
- Components receive typed props and render based on presence or absence of data (e.g., null running trade).

**Section sources**
- [types.ts:3-50](file://frontend/src/types.ts#L3-L50)

### Component Composition Strategy
- App composes child components and passes them typed props derived from centralized state.
- ControlPanel receives callbacks to trigger bot actions via REST.
- RunningTrade maintains internal state for countdown timers independent of App state.
- TradeHistory is a pure presentation component with no internal state.

**Section sources**
- [App.tsx:150-173](file://frontend/src/App.tsx#L150-L173)
- [RunningTrade.tsx:8-18](file://frontend/src/components/RunningTrade.tsx#L8-L18)

## Dependency Analysis
Frontend dependencies:
- React and React DOM for rendering.
- Axios for REST API calls.
- TailwindCSS for styling.
- TypeScript for type safety.

Build and dev dependencies:
- Vite for bundling and development server.
- TailwindCSS plugin and PostCSS.
- React plugin for Vite.

Backend integration:
- REST endpoints: /api/portfolio, /api/trades, /api/running, /api/status, and bot control endpoints.
- WebSocket endpoint: /api/ws streaming updates.

```mermaid
graph LR
A["App.tsx"] --> |dispatch| S["Reducer State"]
A --> |REST| B["FastAPI routes.py"]
A --> |WebSocket| W["useWebSocket.ts"]
W --> |messages| A
B --> |responses| A
B --> |broadcast| Q["bot_state.py Queue"]
Q --> |queue.get| W
```

**Diagram sources**
- [App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

**Section sources**
- [package.json:11-26](file://frontend/package.json#L11-L26)
- [routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:147-170](file://backend/app/bot/state.py#L147-L170)

## Performance Considerations
- WebSocket message buffer: The hook keeps a bounded history of messages to prevent memory growth. This reduces rendering churn by batching updates.
- Periodic REST polling: Initial data is fetched every 15 seconds as a fallback when WebSocket is not yet ready, ensuring the UI remains populated.
- Component-level timers: RunningTrade maintains a local countdown timer to avoid unnecessary re-renders in parent components.
- Rendering optimization: Child components rely on shallow prop equality; memoization is not required for primitive arrays/objects in this codebase.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Backend not reachable:
  - Symptoms: Initial REST calls fail, UI shows offline indicator.
  - Resolution: Confirm backend is running and accessible. The App component logs a message and continues attempting retries.
- WebSocket disconnections:
  - Symptoms: Live indicator turns red; messages stop updating.
  - Resolution: The hook automatically reconnects every 3 seconds. Inspect browser console for error logs.
- Parsing errors:
  - Symptoms: WS parse error logged.
  - Resolution: Verify backend message format matches WSMessage interface.
- Bot control failures:
  - Symptoms: Button actions do not take effect.
  - Resolution: Check backend logs for engine initialization and status transitions.

**Section sources**
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [routes.py:87-171](file://backend/app/api/routes.py#L87-L171)

## Conclusion
The dashboard uses a clean separation of concerns: a central App orchestrating state and integrations, typed interfaces for predictable data contracts, and modular components for distinct UI areas. Real-time updates are handled via a robust WebSocket hook with automatic reconnection, while REST endpoints provide reliable initial data. The responsive layout and Tailwind-based styling ensure a consistent experience across devices.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Endpoints and WebSocket Messages
- REST endpoints:
  - GET /api/portfolio → PortfolioResponse
  - GET /api/trades → List[TradeResponse]
  - GET /api/running → {"trades": ActiveTrades[]}
  - GET /api/status → BotStatusResponse
  - POST /api/bot/start → BotActionResponse
  - POST /api/bot/pause → BotActionResponse
  - POST /api/bot/resume → BotActionResponse
  - POST /api/bot/emergency-close → BotActionResponse
- WebSocket endpoint:
  - /api/ws streams messages of types: portfolio, trades, running_trade, status, ping.

**Section sources**
- [routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

### Build and Dev Configuration
- Vite server runs on port 3000 with proxy configuration for /api and /ws.
- TailwindCSS configured to scan HTML and TS/JS/TSX files.

**Section sources**
- [vite.config.ts:6-18](file://frontend/vite/vite.config.ts#L6-L18)
- [tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)