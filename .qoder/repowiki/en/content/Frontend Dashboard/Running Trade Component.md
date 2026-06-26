# Running Trade Component

<cite>
**Referenced Files in This Document**
- [RunningTrade.tsx](file://frontend/src/components/RunningTrade.tsx)
- [types.ts](file://frontend/src/types.ts)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [App.tsx](file://frontend/src/App.tsx)
- [Portfolio.tsx](file://frontend/src/components/Portfolio.tsx)
- [TradeHistory.tsx](file://frontend/src/components/TradeHistory.tsx)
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

## Introduction
The Running Trade component displays the currently active trade in real-time, showing directional positions across exchanges, notional value, leverage, remaining time until funding, and current profit/loss. It integrates with the WebSocket stream for live updates and maintains an internal countdown timer synchronized with the backend's time-to-funding calculation.

## Project Structure
The Running Trade component is part of the frontend dashboard and works alongside other dashboard components and the backend WebSocket service.

```mermaid
graph TB
subgraph "Frontend"
App["App.tsx<br/>Main dashboard controller"]
RT["RunningTrade.tsx<br/>Active trade display"]
WS["useWebSocket.ts<br/>WebSocket hook"]
Types["types.ts<br/>Shared types"]
Portfolio["Portfolio.tsx<br/>Portfolio display"]
History["TradeHistory.tsx<br/>Completed trades"]
end
subgraph "Backend"
Routes["routes.py<br/>WebSocket endpoint"]
State["state.py<br/>Bot state & WS broadcasting"]
end
App --> RT
App --> WS
App --> Portfolio
App --> History
WS --> Routes
Routes --> State
State --> Routes
```

**Diagram sources**
- [App.tsx:58-176](file://frontend/src/App.tsx#L58-L176)
- [RunningTrade.tsx:8-79](file://frontend/src/components/RunningTrade.tsx#L8-L79)
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)
- [routes.py:177-221](file://backend/app/api/routes.py#L177-L221)
- [state.py:147-203](file://backend/app/bot/state.py#L147-L203)

**Section sources**
- [App.tsx:58-176](file://frontend/src/App.tsx#L58-L176)
- [RunningTrade.tsx:8-79](file://frontend/src/components/RunningTrade.tsx#L8-L79)
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)
- [routes.py:177-221](file://backend/app/api/routes.py#L177-L221)
- [state.py:147-203](file://backend/app/bot/state.py#L147-L203)

## Core Components
The Running Trade component consists of:
- Props interface defining the trade data contract
- Real-time countdown timer synchronized with backend time remaining
- Visual layout with exchange sides, notional value, leverage, time to funding, and current P&L
- Responsive display that handles missing active trade states

Key implementation patterns:
- React functional component with local state for countdown
- useEffect for initialization and cleanup timers
- Formatted display helpers for time and currency values
- Conditional styling based on positive/negative P&L

**Section sources**
- [RunningTrade.tsx:4-24](file://frontend/src/components/RunningTrade.tsx#L4-L24)
- [RunningTrade.tsx:8-79](file://frontend/src/components/RunningTrade.tsx#L8-L79)

## Architecture Overview
The Running Trade component participates in a reactive data flow from backend to frontend:

```mermaid
sequenceDiagram
participant Backend as "Backend BotState"
participant WS as "WebSocket Endpoint"
participant Hook as "useWebSocket Hook"
participant App as "App Reducer"
participant RT as "RunningTrade Component"
Backend->>WS : "broadcast_ws('running_trade', data)"
WS->>Hook : "JSON message"
Hook->>App : "messages array update"
App->>RT : "dispatch SET_RUNNING_TRADE"
RT->>RT : "setCountdown(time_remaining_seconds)"
RT->>RT : "setInterval(-1 every second)"
RT-->>RT : "formatCountdown(minutes : seconds)"
```

**Diagram sources**
- [state.py:158-169](file://backend/app/bot/state.py#L158-L169)
- [routes.py:177-221](file://backend/app/api/routes.py#L177-L221)
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [App.tsx:62-83](file://frontend/src/App.tsx#L62-L83)
- [RunningTrade.tsx:11-24](file://frontend/src/components/RunningTrade.tsx#L11-L24)

## Detailed Component Analysis

### Props Interface and Data Contract
The component expects a single prop containing the active trade data:

```mermaid
classDiagram
class RunningTradeProps {
+trade : RunningTrade | null
}
class RunningTrade {
+string coin
+string delta_side
+string coinswitch_side
+number notional_value
+number leverage
+string | null entry_time
+number time_remaining_seconds
+number current_pnl
}
RunningTradeProps --> RunningTrade : "consumes"
```

**Diagram sources**
- [RunningTrade.tsx:4-6](file://frontend/src/components/RunningTrade.tsx#L4-L6)
- [types.ts:30-39](file://frontend/src/types.ts#L30-L39)

The component gracefully handles absence of active trade by displaying a placeholder message.

**Section sources**
- [RunningTrade.tsx:4-6](file://frontend/src/components/RunningTrade.tsx#L4-L6)
- [types.ts:30-39](file://frontend/src/types.ts#L30-L39)

### Real-Time Countdown Timer
The component maintains a local countdown synchronized with backend-provided time remaining:

```mermaid
flowchart TD
Start([Mount Component]) --> CheckTrade{"Has trade?"}
CheckTrade --> |No| RenderEmpty["Render empty state"]
CheckTrade --> |Yes| InitCountdown["Initialize countdown from trade.time_remaining_seconds"]
InitCountdown --> StartTimer["Set up 1-second interval"]
StartTimer --> Tick["On tick: countdown = max(0, countdown - 1)"]
Tick --> UpdateDisplay["Re-render with formatted time"]
UpdateDisplay --> Tick
StartTimer --> Cleanup["Cleanup on unmount"]
```

**Diagram sources**
- [RunningTrade.tsx:11-18](file://frontend/src/components/RunningTrade.tsx#L11-L18)
- [RunningTrade.tsx:20-24](file://frontend/src/components/RunningTrade.tsx#L20-L24)

The timer formatting converts seconds to MM:SS display format.

**Section sources**
- [RunningTrade.tsx:11-24](file://frontend/src/components/RunningTrade.tsx#L11-L24)

### Visual Presentation and Layout
The component renders a responsive grid layout with the following sections:
- Exchange sides (Delta Exchange and CoinSwitch) with color-coded directional indicators
- Notional value display with currency formatting
- Leverage multiplier display
- Time to funding countdown in monospace font
- Current profit/loss with positive/negative color coding

**Section sources**
- [RunningTrade.tsx:35-77](file://frontend/src/components/RunningTrade.tsx#L35-L77)

### WebSocket Integration and State Management
The component receives data through the main App reducer, which processes WebSocket messages:

```mermaid
sequenceDiagram
participant WS as "WebSocket Messages"
participant App as "App.useReducer"
participant RT as "RunningTrade"
WS->>App : "messages array update"
App->>App : "process last message"
App->>RT : "dispatch SET_RUNNING_TRADE"
RT->>RT : "update countdown state"
RT-->>RT : "re-render with new data"
```

**Diagram sources**
- [App.tsx:62-83](file://frontend/src/App.tsx#L62-L83)
- [useWebSocket.ts:23-32](file://frontend/src/hooks/useWebSocket.ts#L23-L32)

The WebSocket hook manages connection lifecycle with automatic reconnection and message buffering.

**Section sources**
- [App.tsx:60-83](file://frontend/src/App.tsx#L60-L83)
- [useWebSocket.ts:8-62](file://frontend/src/hooks/useWebSocket.ts#L8-L62)

### Backend Data Flow
The backend maintains active trade state and broadcasts updates:

```mermaid
classDiagram
class BotState {
+Dict~str,ActiveTradeInfo~ active_trades
+broadcast_ws(msg_type, data)
+get_active_trades_list() dict[]
}
class ActiveTradeInfo {
+string coin
+string delta_side
+string coinswitch_side
+float notional_value
+int leverage
+datetime entry_time
+int time_remaining_seconds
+float current_pnl
}
BotState --> ActiveTradeInfo : "manages"
```

**Diagram sources**
- [state.py:46-203](file://backend/app/bot/state.py#L46-L203)

**Section sources**
- [state.py:128-203](file://backend/app/bot/state.py#L128-L203)
- [routes.py:177-221](file://backend/app/api/routes.py#L177-L221)

## Dependency Analysis
The Running Trade component has minimal direct dependencies but participates in several data flow chains:

```mermaid
graph LR
Types["types.ts<br/>RunningTrade interface"] --> RT["RunningTrade.tsx"]
WS["useWebSocket.ts<br/>WebSocket hook"] --> App["App.tsx<br/>Reducer"]
App --> RT
State["state.py<br/>BotState"] --> Routes["routes.py<br/>WebSocket endpoint"]
Routes --> WS
```

**Diagram sources**
- [types.ts:30-39](file://frontend/src/types.ts#L30-L39)
- [RunningTrade.tsx:1-2](file://frontend/src/components/RunningTrade.tsx#L1-L2)
- [useWebSocket.ts:1-2](file://frontend/src/hooks/useWebSocket.ts#L1-L2)
- [App.tsx:1-8](file://frontend/src/App.tsx#L1-L8)
- [state.py:46-203](file://backend/app/bot/state.py#L46-L203)
- [routes.py:177-221](file://backend/app/api/routes.py#L177-L221)

**Section sources**
- [types.ts:30-39](file://frontend/src/types.ts#L30-L39)
- [RunningTrade.tsx:1-2](file://frontend/src/components/RunningTrade.tsx#L1-L2)
- [useWebSocket.ts:1-2](file://frontend/src/hooks/useWebSocket.ts#L1-L2)
- [App.tsx:1-8](file://frontend/src/App.tsx#L1-L8)
- [state.py:46-203](file://backend/app/bot/state.py#L46-L203)
- [routes.py:177-221](file://backend/app/api/routes.py#L177-L221)

## Performance Considerations
- The component uses a lightweight local timer that updates every second, which is efficient for UI rendering
- No heavy computations are performed; formatting occurs during render
- The WebSocket connection automatically reconnects on failure, maintaining resilience
- The App reducer efficiently processes only the latest message, preventing memory accumulation

## Troubleshooting Guide
Common issues and resolutions:

### WebSocket Disconnections
- Verify backend WebSocket endpoint is reachable at the configured URL
- Check browser console for WebSocket errors
- Confirm automatic reconnection is functioning (3-second retry intervals)

### Missing Active Trade Data
- Ensure the backend has active trades in state
- Verify the WebSocket is broadcasting running_trade messages
- Check that the App reducer properly dispatches SET_RUNNING_TRADE actions

### Timer Synchronization Issues
- Confirm time_remaining_seconds is being updated by the backend
- Verify the component receives updated trade data through the reducer
- Check for proper cleanup of intervals on component unmount

**Section sources**
- [useWebSocket.ts:34-50](file://frontend/src/hooks/useWebSocket.ts#L34-L50)
- [App.tsx:62-83](file://frontend/src/App.tsx#L62-L83)
- [RunningTrade.tsx:11-18](file://frontend/src/components/RunningTrade.tsx#L11-L18)

## Conclusion
The Running Trade component provides a focused, real-time view of active trading positions with clean separation of concerns between data fetching, state management, and presentation. Its design emphasizes simplicity and reliability through React hooks, WebSocket integration, and a straightforward props interface that clearly defines the expected data structure.