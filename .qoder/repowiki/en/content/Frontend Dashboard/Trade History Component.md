# Trade History Component

<cite>
**Referenced Files in This Document**
- [TradeHistory.tsx](file://frontend/src/components/TradeHistory.tsx)
- [types.ts](file://frontend/src/types.ts)
- [App.tsx](file://frontend/src/App.tsx)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [routes.py](file://backend/app/api/routes.py)
- [models.py](file://backend/app/models.py)
- [schemas.py](file://backend/app/schemas.py)
- [state.py](file://backend/app/bot/state.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [index.css](file://frontend/src/index.css)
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
The Trade History component displays completed arbitrage trades with essential metrics for performance analysis. It renders historical trade data in a responsive table, shows win/loss indicators via color-coded profit and loss values, and integrates with both REST API endpoints and WebSocket streams for real-time updates. The component focuses on clarity and usability, presenting coin pair, entry/exit timestamps, and net profit figures.

## Project Structure
The Trade History component resides in the frontend under the components directory and is integrated into the main dashboard layout. It consumes typed trade data from the global application state, which is populated via REST requests and WebSocket subscriptions.

```mermaid
graph TB
subgraph "Frontend"
App["App.tsx<br/>Dashboard orchestration"]
TH["TradeHistory.tsx<br/>Trade history table"]
WS["useWebSocket.ts<br/>WebSocket hook"]
Types["types.ts<br/>Shared TypeScript types"]
end
subgraph "Backend"
Routes["routes.py<br/>REST API & WebSocket"]
State["state.py<br/>Bot state & trade history"]
Models["models.py<br/>Database models"]
Schemas["schemas.py<br/>Pydantic schemas"]
Strat["arbitrage.py<br/>PnL calculations"]
end
App --> TH
App --> WS
TH --> Types
App --> Routes
WS --> Routes
Routes --> State
State --> Models
Routes --> Schemas
Strat --> Models
```

**Diagram sources**
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [arbitrage.py:246-342](file://backend/app/strategy/arbitrage.py#L246-L342)

**Section sources**
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)

## Core Components
- TradeHistory component: Renders a responsive table of completed trades with coin, timestamps, and net profit. Implements win/loss coloring and localized numeric formatting.
- Trade data model: Typed interface defines trade fields including identifiers, pricing, quantities, direction, funding, fees, net profit, and status.
- Application state: Manages portfolio, trades, running trade, and bot status. Populated via REST and WebSocket.
- Backend API: Provides REST endpoints for trades and WebSocket stream for live updates.

Key responsibilities:
- Display historical trades efficiently with minimal DOM overhead.
- Present PnL clearly using positive/negative color indicators.
- Integrate with real-time data streams for timely updates.

**Section sources**
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [types.ts:11-28](file://frontend/src/types.ts#L11-L28)
- [App.tsx:13-56](file://frontend/src/App.tsx#L13-L56)

## Architecture Overview
The Trade History component participates in a dual-data pipeline:
- Initial load via REST GET /api/trades
- Real-time updates via WebSocket /api/ws

```mermaid
sequenceDiagram
participant Client as "Browser"
participant App as "App.tsx"
participant WS as "useWebSocket.ts"
participant API as "routes.py"
participant State as "state.py"
Client->>App : Render dashboard
App->>API : GET /api/trades (initial)
API-->>App : Completed trades (limited)
App->>App : Dispatch SET_TRADES
App->>Client : Pass trades to TradeHistory
WS->>API : Connect /api/ws
API-->>WS : Initial portfolio/status/trades
API-->>WS : Live updates (trades)
WS-->>App : Messages array
App->>App : Dispatch SET_TRADES (on trades)
App->>Client : Re-render TradeHistory
```

**Diagram sources**
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)
- [useWebSocket.ts:14-61](file://frontend/src/hooks/useWebSocket.ts#L14-L61)
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:143-145](file://backend/app/bot/state.py#L143-L145)

## Detailed Component Analysis

### Props Interface and Data Model
- Props: The component accepts a single prop, trades, which is an array of Trade objects.
- Trade interface: Defines fields such as coin, entry_time, exit_time, pricing, position details, direction, funding, fees, net_profit, and optional id/status.

Rendering behavior:
- Empty state: Displays a centered message when no trades are present.
- Table layout: Shows coin, entry time, exit time, and P&L in a compact table.
- Win/loss indicator: Uses green for positive net profit and red for negative net profit.
- Formatting: Localizes numeric PnL values to two decimal places and formats timestamps via locale string conversion.

Sorting and filtering:
- Sorting: Trades are sorted by exit_time descending on the backend.
- Filtering: Only completed trades are returned by the REST endpoint.
- Pagination: Not implemented in the frontend; backend limits results to a small number for initial load.

Responsive design:
- Horizontal scrolling container enables viewing on narrow screens.
- Tailwind utilities provide spacing, typography, and color theming aligned with dark mode.

Accessibility:
- Semantic table markup with thead/tbody.
- Color alone is not relied upon for conveying PnL sign; positive/negative prefixes and numeric formatting support readability.

**Section sources**
- [TradeHistory.tsx:3-61](file://frontend/src/components/TradeHistory.tsx#L3-L61)
- [types.ts:11-28](file://frontend/src/types.ts#L11-L28)
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)

### PnL Calculation and Data Flow
Profit and loss values originate from the trading strategy and are persisted to the database upon trade completion. The backend calculates PnL during exit processing and updates the trade record with funding received, fees paid, and net profit.

```mermaid
flowchart TD
Start(["Exit triggered"]) --> Calc["Calculate PnL<br/>_calculate_pnl()"]
Calc --> SaveExit["_update_trade_exit()<br/>Persist exit data + PnL"]
SaveExit --> Broadcast["Broadcast via WebSocket"]
Broadcast --> WSMsg["WS Message: trades"]
WSMsg --> AppDispatch["App dispatch SET_TRADES"]
AppDispatch --> Render["Render TradeHistory"]
```

**Diagram sources**
- [arbitrage.py:246-286](file://backend/app/strategy/arbitrage.py#L246-L286)
- [arbitrage.py:308-333](file://backend/app/strategy/arbitrage.py#L308-L333)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:136-145](file://backend/app/bot/state.py#L136-L145)

**Section sources**
- [arbitrage.py:246-286](file://backend/app/strategy/arbitrage.py#L246-L286)
- [arbitrage.py:308-333](file://backend/app/strategy/arbitrage.py#L308-L333)
- [models.py:19-58](file://backend/app/models.py#L19-L58)
- [schemas.py:18-38](file://backend/app/schemas.py#L18-L38)

### API Integration and Data Loading
- REST endpoint: GET /api/trades returns the most recent completed trades, ordered by exit_time descending and limited by the backend.
- WebSocket endpoint: /api/ws streams initial state and subsequent updates, including trades.
- Frontend consumption: App.tsx fetches initial data via axios and subscribes to WebSocket messages. On receiving trades, it updates the global state and re-renders the TradeHistory component.

Loading and error handling:
- Initial fetch uses Promise.all to parallelize requests.
- WebSocket maintains automatic reconnection and queues up to a bounded number of messages.
- Empty state is shown when trades array is empty.

**Section sources**
- [routes.py:50-61](file://backend/app/api/routes.py#L50-L61)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [App.tsx:85-108](file://frontend/src/App.tsx#L85-L108)
- [useWebSocket.ts:14-61](file://frontend/src/hooks/useWebSocket.ts#L14-L61)

### Table Layout and Visual Design
- Container: Rounded corners, padding, and shadow for card-like presentation.
- Header: Light gray header row with column labels.
- Rows: Hover effect for interactivity; borders separate entries.
- PnL cell: Right-aligned, bold, with color-coded text indicating profitability.
- Timestamps: Formatted via locale string conversion; fallback for invalid values.

Responsive considerations:
- overflow-x-auto allows horizontal scrolling on small screens.
- Tailwind grid layout in the parent ensures appropriate column sizing.

Accessibility considerations:
- Proper table semantics aid screen readers.
- Color plus text formatting convey value meaning.

**Section sources**
- [TradeHistory.tsx:17-61](file://frontend/src/components/TradeHistory.tsx#L17-L61)
- [tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)

## Dependency Analysis
The Trade History component depends on:
- Typed trade data from the global state managed by App.tsx.
- WebSocket messages from useWebSocket.ts for real-time updates.
- Backend REST and WebSocket endpoints for data supply.

```mermaid
graph LR
TH["TradeHistory.tsx"] --> Types["types.ts"]
TH --> App["App.tsx"]
App --> WS["useWebSocket.ts"]
App --> Routes["routes.py"]
Routes --> State["state.py"]
State --> Models["models.py"]
Routes --> Schemas["schemas.py"]
Strat["arbitrage.py"] --> Models
```

**Diagram sources**
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [types.ts:11-28](file://frontend/src/types.ts#L11-L28)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [models.py:1-73](file://backend/app/models.py#L1-L73)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [arbitrage.py:246-342](file://backend/app/strategy/arbitrage.py#L246-L342)

**Section sources**
- [TradeHistory.tsx:1-62](file://frontend/src/components/TradeHistory.tsx#L1-L62)
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)

## Performance Considerations
- Rendering cost: The component maps over the trades array; for large histories, consider virtualization or pagination.
- Network efficiency: REST endpoint limits results; WebSocket batches updates to a bounded queue.
- Formatting: Locale-based number formatting is efficient but should avoid excessive re-renders by keeping data normalized.
- Memory: WebSocket message queue caps prevent unbounded growth; ensure cleanup on unmount.

## Troubleshooting Guide
Common issues and resolutions:
- No trades displayed:
  - Verify REST endpoint returns data and App dispatches SET_TRADES.
  - Confirm WebSocket messages include trades and are processed by the reducer.
- Incorrect timestamps:
  - Ensure ISO timestamps are valid; the component falls back to original value on parse errors.
- PnL not updating:
  - Check WebSocket broadcasts and App message handling for trades.
  - Confirm backend PnL calculations and database updates occur on exit.
- Empty state persists:
  - Confirm initial REST fetch completes and trades array populates.

**Section sources**
- [TradeHistory.tsx:8-15](file://frontend/src/components/TradeHistory.tsx#L8-L15)
- [App.tsx:63-83](file://frontend/src/App.tsx#L63-L83)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

## Conclusion
The Trade History component provides a focused, responsive view of completed trades with clear profitability indicators. Its integration with REST and WebSocket ensures timely updates, while the typed data model and structured layout support maintainability and accessibility. Future enhancements could include pagination, advanced filtering, and trend visualization for deeper analytics.