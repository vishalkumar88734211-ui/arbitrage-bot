# Portfolio Component

<cite>
**Referenced Files in This Document**
- [Portfolio.tsx](file://frontend/src/components/Portfolio.tsx)
- [types.ts](file://frontend/src/types.ts)
- [App.tsx](file://frontend/src/App.tsx)
- [useWebSocket.ts](file://frontend/src/hooks/useWebSocket.ts)
- [routes.py](file://backend/app/api/routes.py)
- [state.py](file://backend/app/bot/state.py)
- [schemas.py](file://backend/app/schemas.py)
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
This document provides comprehensive technical documentation for the Portfolio component, focusing on the balance display functionality for Delta Exchange and CoinSwitch, combined portfolio value calculation, and real-time PnL tracking. It covers the component's props interface, TypeScript type definitions, data formatting patterns, visual presentation with color-coded profit/loss indicators, responsive layout considerations, update frequency, examples of portfolio data structures, calculation methods for combined value, integration with WebSocket portfolio updates, styling patterns using Tailwind CSS classes, and accessibility considerations.

## Project Structure
The Portfolio component is part of a React-based frontend that integrates with a FastAPI backend via REST and WebSocket protocols. The frontend manages state locally and receives real-time updates through a WebSocket connection. The backend maintains a singleton state object that aggregates portfolio metrics across exchanges and broadcasts updates to subscribed clients.

```mermaid
graph TB
subgraph "Frontend"
A[App.tsx]
B[Portfolio.tsx]
C[useWebSocket.ts]
D[types.ts]
E[index.css]
F[tailwind.config.js]
end
subgraph "Backend"
G[routes.py]
H[state.py]
I[schemas.py]
end
A --> B
A --> C
A --> D
B --> D
C --> G
G --> H
H --> I
E --> F
```

**Diagram sources**
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)
- [tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)

**Section sources**
- [App.tsx:1-177](file://frontend/src/App.tsx#L1-L177)
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [useWebSocket.ts:1-63](file://frontend/src/hooks/useWebSocket.ts#L1-L63)
- [types.ts:1-51](file://frontend/src/types.ts#L1-L51)
- [routes.py:1-222](file://backend/app/api/routes.py#L1-L222)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [schemas.py:1-71](file://backend/app/schemas.py#L1-L71)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)
- [tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)

## Core Components
The Portfolio component renders four primary metrics:
- Delta Exchange balance
- CoinSwitch balance
- Combined portfolio value (sum of both balances)
- Current PnL (profit/loss)
- Today's profit (additional daily metric)

It uses Tailwind CSS classes for styling and dynamic color coding based on numeric sign for profit/loss indicators.

Key TypeScript interfaces:
- Portfolio: Defines the shape of portfolio data passed to the component
- WSMessage: Describes WebSocket message structure with type and data fields

**Section sources**
- [Portfolio.tsx:1-46](file://frontend/src/components/Portfolio.tsx#L1-L46)
- [types.ts:3-9](file://frontend/src/types.ts#L3-L9)
- [types.ts:47-50](file://frontend/src/types.ts#L47-L50)

## Architecture Overview
The Portfolio component integrates with the backend through two channels:
- REST API for initial data fetch
- WebSocket for real-time updates

The backend maintains a singleton state object that calculates combined portfolio value and distributes updates to subscribed clients.

```mermaid
sequenceDiagram
participant FE as "Frontend App"
participant WS as "useWebSocket Hook"
participant BE as "FastAPI Routes"
participant State as "BotState"
participant Comp as "Portfolio Component"
FE->>WS : Initialize WebSocket connection
WS->>BE : Connect to ws : //localhost : 8000/api/ws
BE->>State : Subscribe to WebSocket updates
BE-->>WS : Initial state (portfolio, status, trades)
WS-->>FE : Messages array
FE->>FE : Dispatch SET_PORTFOLIO action
FE->>Comp : Render Portfolio with latest data
State->>State : update_portfolio(delta, coinswitch, current_pnl, today_profit)
State->>BE : Broadcast portfolio update
BE->>WS : Send {"type" : "portfolio","data" : snapshot}
WS-->>FE : Append to messages
FE->>FE : Dispatch SET_PORTFOLIO action
FE->>Comp : Re-render with updated data
```

**Diagram sources**
- [App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [useWebSocket.ts:8-61](file://frontend/src/hooks/useWebSocket.ts#L8-L61)
- [routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [state.py:114-127](file://backend/app/bot/state.py#L114-L127)

## Detailed Component Analysis

### Props Interface and TypeScript Types
The Portfolio component expects a single prop: portfolio, typed as Portfolio from the shared types module. The Portfolio interface defines five numeric fields representing financial metrics.

```mermaid
classDiagram
class Portfolio {
+number delta_balance
+number coinswitch_balance
+number combined_value
+number current_pnl
+number today_profit
}
class WSMessage {
+string type
+any data
}
class PortfolioProps {
+Portfolio portfolio
}
PortfolioProps --> Portfolio : "uses"
```

**Diagram sources**
- [types.ts:3-9](file://frontend/src/types.ts#L3-L9)
- [types.ts:47-50](file://frontend/src/types.ts#L47-L50)
- [Portfolio.tsx:3-5](file://frontend/src/components/Portfolio.tsx#L3-L5)

**Section sources**
- [Portfolio.tsx:1-6](file://frontend/src/components/Portfolio.tsx#L1-L6)
- [types.ts:3-9](file://frontend/src/types.ts#L3-L9)

### Data Formatting Patterns
The component formats numeric values using locale-aware formatting with fixed decimal places. Currency formatting is applied consistently across all displayed values.

Formatting characteristics:
- Two decimal places for USD amounts
- Sign prefix for positive values in PnL displays
- Consistent typography hierarchy (labels, values, totals)

**Section sources**
- [Portfolio.tsx:14-41](file://frontend/src/components/Portfolio.tsx#L14-L41)

### Visual Presentation and Color Coding
The component employs Tailwind CSS for responsive layout and color-coded indicators:
- Dark theme with gray backgrounds and blue accents
- Green/red color coding for profit/loss indicators
- Responsive grid layout (two columns on larger screens)
- Typography hierarchy with bold labels and large value displays

Color scheme rationale:
- Blue accent for section headers
- Cyan for combined value highlights
- Green for positive PnL
- Red for negative PnL
- Gray backgrounds for cards and containers

**Section sources**
- [Portfolio.tsx:9-44](file://frontend/src/components/Portfolio.tsx#L9-L44)

### Real-time Integration and Update Frequency
The Portfolio component receives updates through a WebSocket connection with automatic reconnection logic. The frontend maintains a local state that reflects the latest portfolio snapshot received from the backend.

Update mechanisms:
- WebSocket subscription with automatic reconnection
- Message filtering (ignoring ping messages)
- Local state management via useReducer
- Initial REST fetch with periodic refresh

Update frequency considerations:
- Backend sends keepalive messages (ping) to maintain connection
- Frontend processes updates as they arrive
- REST fallback refresh occurs every 15 seconds

**Section sources**
- [useWebSocket.ts:8-61](file://frontend/src/hooks/useWebSocket.ts#L8-L61)
- [App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [routes.py:213-215](file://backend/app/api/routes.py#L213-L215)

### Calculation Methods for Combined Value
The backend calculates the combined portfolio value by summing individual exchange balances. This calculation is performed in the state management layer and exposed through the portfolio snapshot.

Calculation process:
- Sum delta_balance and coinswitch_balance
- Round to two decimal places for display consistency
- Include in portfolio dictionary for API responses

**Section sources**
- [state.py:114-127](file://backend/app/bot/state.py#L114-L127)
- [state.py:179-187](file://backend/app/bot/state.py#L179-L187)

### Portfolio Data Structure Examples
Example portfolio snapshots demonstrate the expected data format and typical values:

```mermaid
erDiagram
PORTFOLIO {
number delta_balance
number coinswitch_balance
number combined_value
number current_pnl
number today_profit
}
PORTFOLIO {
12500.75
8750.25
21251.00
1251.00
500.25
}
```

**Diagram sources**
- [types.ts:3-9](file://frontend/src/types.ts#L3-L9)

**Section sources**
- [types.ts:3-9](file://frontend/src/types.ts#L3-L9)

### Integration with WebSocket Portfolio Updates
The Portfolio component participates in a broader dashboard architecture that streams multiple data types over WebSocket. The frontend processes incoming messages and updates the portfolio state accordingly.

Message handling flow:
- Receive WebSocket messages
- Filter out ping keepalive messages
- Dispatch SET_PORTFOLIO action on portfolio updates
- Re-render component with fresh data

**Section sources**
- [App.tsx:62-83](file://frontend/src/App.tsx#L62-L83)
- [routes.py:187-207](file://backend/app/api/routes.py#L187-L207)

### Styling Patterns Using Tailwind CSS
The component leverages Tailwind utility classes for consistent styling:
- Background colors: gray-800, gray-700
- Text colors: white, gray-400, blue-400, cyan-400, green-400, red-400
- Spacing: padding, margins, gaps for layout
- Typography: font sizes, weights, and line heights
- Responsive design: grid layouts adapting to screen size

Styling considerations:
- Dark theme compatibility
- Accessibility contrast ratios
- Responsive breakpoints
- Consistent spacing patterns

**Section sources**
- [Portfolio.tsx:9-44](file://frontend/src/components/Portfolio.tsx#L9-L44)
- [tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)
- [index.css:1-21](file://frontend/src/index.css#L1-L21)

### Accessibility Considerations
The component follows basic accessibility guidelines:
- Sufficient color contrast for text and indicators
- Semantic HTML structure with headings and paragraphs
- Clear visual hierarchy for information scanning
- Responsive design for various screen sizes
- Dynamic color changes for state indication

Accessibility enhancements could include:
- ARIA labels for critical data
- Keyboard navigation support
- Screen reader friendly descriptions
- Focus management for interactive elements

**Section sources**
- [Portfolio.tsx:9-44](file://frontend/src/components/Portfolio.tsx#L9-L44)

## Dependency Analysis
The Portfolio component has minimal external dependencies and relies on shared TypeScript interfaces for type safety.

```mermaid
graph LR
A[Portfolio.tsx] --> B[types.ts]
A --> C[React]
A --> D[Tailwind CSS]
E[App.tsx] --> A
E --> F[useWebSocket.ts]
F --> G[routes.py]
G --> H[state.py]
H --> I[schemas.py]
```

**Diagram sources**
- [Portfolio.tsx:1](file://frontend/src/components/Portfolio.tsx#L1)
- [types.ts:1](file://frontend/src/types.ts#L1)
- [App.tsx:1](file://frontend/src/App.tsx#L1)
- [useWebSocket.ts:1](file://frontend/src/hooks/useWebSocket.ts#L1)
- [routes.py:1](file://backend/app/api/routes.py#L1)
- [state.py:1](file://backend/app/bot/state.py#L1)
- [schemas.py:1](file://backend/app/schemas.py#L1)

**Section sources**
- [Portfolio.tsx:1](file://frontend/src/components/Portfolio.tsx#L1)
- [types.ts:1](file://frontend/src/types.ts#L1)
- [App.tsx:1](file://frontend/src/App.tsx#L1)
- [useWebSocket.ts:1](file://frontend/src/hooks/useWebSocket.ts#L1)
- [routes.py:1](file://backend/app/api/routes.py#L1)
- [state.py:1](file://backend/app/bot/state.py#L1)
- [schemas.py:1](file://backend/app/schemas.py#L1)

## Performance Considerations
- The component performs lightweight rendering with minimal DOM manipulation
- Number formatting uses efficient locale-aware methods
- WebSocket connection includes automatic reconnection with exponential backoff
- Local state updates are batched through React's component lifecycle
- Tailwind CSS utility classes minimize custom CSS overhead

Optimization opportunities:
- Memoize formatted values to prevent unnecessary recalculations
- Debounce WebSocket message processing if needed
- Consider virtualization for large datasets (not applicable here)
- Lazy load components if bundle size becomes a concern

## Troubleshooting Guide
Common issues and resolutions:

Connection problems:
- Verify WebSocket URL configuration matches backend endpoint
- Check network connectivity between frontend and backend
- Monitor console for WebSocket error messages
- Confirm automatic reconnection behavior

Data display issues:
- Validate Portfolio interface matches backend response structure
- Check number formatting consistency across components
- Verify currency symbol placement and decimal precision
- Ensure color coding logic handles edge cases (zero values)

State synchronization:
- Confirm useReducer dispatches are triggered by WebSocket messages
- Verify initial REST fetch completes successfully
- Check that messages array is processed correctly
- Validate component re-renders with updated props

Backend integration:
- Review bot state update methods and rounding logic
- Confirm WebSocket broadcasting includes all required message types
- Verify portfolio calculation accuracy and timing
- Check error handling and logging throughout the pipeline

**Section sources**
- [useWebSocket.ts:14-51](file://frontend/src/hooks/useWebSocket.ts#L14-L51)
- [App.tsx:62-83](file://frontend/src/App.tsx#L62-L83)
- [state.py:114-127](file://backend/app/bot/state.py#L114-L127)

## Conclusion
The Portfolio component provides a focused, efficient display of multi-exchange portfolio metrics with real-time updates. Its clean separation of concerns, strong typing, and responsive design make it a robust foundation for financial dashboards. The component's integration with the backend state management ensures accurate calculations and timely updates, while the styling system provides a consistent, accessible user experience across different devices and screen sizes.