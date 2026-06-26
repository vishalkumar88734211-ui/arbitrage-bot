# Getting Started

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/package.json](file://frontend/package.json)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/config.py](file://backend/app/config.py)
- [backend/app/exchanges/base.py](file://backend/app/exchanges/base.py)
- [backend/app/bot/engine.py](file://backend/app/bot/engine.py)
- [backend/app/api/routes.py](file://backend/app/api/routes.py)
- [frontend/src/App.tsx](file://frontend/src/App.tsx)
- [frontend/vite.config.ts](file://frontend/vite.config.ts)
- [frontend/tailwind.config.js](file://frontend/tailwind.config.js)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Environment Configuration](#environment-configuration)
5. [Development Environment Setup](#development-environment-setup)
6. [First Run](#first-run)
7. [Architecture Overview](#architecture-overview)
8. [Detailed Component Analysis](#detailed-component-analysis)
9. [Dependency Analysis](#dependency-analysis)
10. [Performance Considerations](#performance-considerations)
11. [Troubleshooting Guide](#troubleshooting-guide)
12. [Conclusion](#conclusion)

## Introduction
This guide helps you install, configure, and operate the Crypto Arbitrage Bot. It covers prerequisites, Docker-based installation, environment setup, development workflows, and first-run verification. The system consists of a FastAPI backend that orchestrates trading logic and a React-based dashboard served by a static web server inside Docker.

## Prerequisites
- Python 3.11 runtime is used in the backend container image.
- Node.js 20 is used to build the frontend.
- Docker and Docker Compose are required to run the system locally.
- Cryptocurrency exchange accounts:
  - Delta Exchange: Requires API key and secret.
  - CoinSwitch: Placeholder included for future integration.
- Optional: Telegram account for notifications.

**Section sources**
- [backend/Dockerfile:1](file://backend/Dockerfile#L1)
- [frontend/Dockerfile:2](file://frontend/Dockerfile#L2)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/package.json:1-27](file://frontend/package.json#L1-L27)

## Installation
Use Docker Compose to build and start the backend and frontend services.

- Build and start services:
  - docker-compose up --build
- Access the dashboard:
  - Frontend: http://localhost:3000
  - Backend API: http://localhost:8000
- Volumes:
  - SQLite database persists under a named volume.

Notes:
- The backend service exposes port 8000 and mounts the backend directory for live reload during development.
- The frontend service builds a static site and serves it via Nginx on port 80, mapped to 3000 on the host.

**Section sources**
- [docker-compose.yml:3-39](file://docker-compose.yml#L3-L39)
- [backend/Dockerfile:1-22](file://backend/Dockerfile#L1-L22)
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)

## Environment Configuration
Configure the backend via environment variables. The application loads settings from a .env file or environment variables.

Key categories:
- Exchange credentials:
  - DELTA_API_KEY, DELTA_API_SECRET, DELTA_BASE_URL
  - COINSWITCH_API_KEY, COINSWITCH_API_SECRET
- Notifications:
  - TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
- Database:
  - DATABASE_URL (default SQLite)
- Trading parameters:
  - PRICE_DIFF_THRESHOLD, CAPITAL_RATIO, FUNDING_ENTRY_WINDOW_MINUTES, FUNDING_EXIT_WINDOW_MINUTES
- Server:
  - BACKEND_HOST, BACKEND_PORT

Validation and defaults:
- Settings are validated and typed using pydantic-settings.
- Defaults are provided for most values.

**Section sources**
- [backend/app/config.py:9-45](file://backend/app/config.py#L9-L45)

## Development Environment Setup
Backend (Python/FastAPI):
- Use the backend service’s mounted volume for live reload.
- The backend container runs Uvicorn with auto-reload enabled.

Frontend (React/Vite):
- The frontend dev server runs on port 3000.
- Vite proxies API requests (/api) to the backend on port 8000.
- WebSocket traffic is proxied to the backend for the dashboard.

Optional: Tailwind CSS is configured for styling.

**Section sources**
- [docker-compose.yml:17](file://docker-compose.yml#L17)
- [frontend/vite.config.ts:4-19](file://frontend/vite.config.ts#L4-L19)
- [frontend/tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)

## First Run
1. Start the stack:
   - docker-compose up --build
2. Health checks:
   - GET http://localhost:8000/ (root)
   - GET http://localhost:8000/health (detailed)
3. Initial data:
   - The dashboard fetches initial data from the backend on load and subscribes to WebSocket updates.
4. Start the bot:
   - Use the dashboard controls to start the bot engine.
   - The backend lifecycle initializes the database and creates the bot engine on startup.
5. Dashboard access:
   - Visit http://localhost:3000 to monitor portfolio, running trades, and history.

Verification checklist:
- Backend logs show initialization and readiness.
- Frontend shows “Live” status and receives WebSocket updates.
- Portfolio and status endpoints return data.

**Section sources**
- [backend/app/main.py:73-90](file://backend/app/main.py#L73-L90)
- [backend/app/main.py:28-50](file://backend/app/main.py#L28-L50)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)

## Architecture Overview
High-level architecture:
- Backend service (FastAPI/Uvicorn) exposes REST endpoints and WebSocket.
- Frontend service (Vite/Nginx) serves the React dashboard and proxies API/WebSocket to the backend.
- Shared network enables inter-service communication.
- Named volume persists the SQLite database.

```mermaid
graph TB
subgraph "Localhost"
FE["Frontend (Nginx on port 3000)"]
BE["Backend (Uvicorn on port 8000)"]
end
subgraph "Services"
BE_Svc["Backend Service<br/>FastAPI + Bot Engine"]
FE_Svc["Frontend Service<br/>Nginx + React"]
end
subgraph "Infrastructure"
Vol["Named Volume<br/>sqlite-data"]
Net["Bridge Network<br/>arbitrage-net"]
end
FE ---|"HTTP API & WS"| BE
FE ---|"Proxy /api & /ws"| BE
BE_Svc --> Vol
BE_Svc --> Net
FE_Svc --> Net
```

**Diagram sources**
- [docker-compose.yml:3-39](file://docker-compose.yml#L3-L39)

## Detailed Component Analysis

### Backend Application Lifecycle
- On startup, the backend initializes the database, constructs the bot engine, and registers routes.
- Health endpoints confirm service readiness and bot engine presence.
- The lifespan manager coordinates startup and shutdown tasks.

```mermaid
sequenceDiagram
participant User as "Operator"
participant Compose as "Docker Compose"
participant Backend as "FastAPI App"
participant DB as "SQLite"
User->>Compose : "docker-compose up"
Compose->>Backend : "Start Uvicorn"
Backend->>DB : "Initialize database"
Backend->>Backend : "Create BotEngine"
Backend-->>User : "Health endpoints available"
```

**Diagram sources**
- [backend/app/main.py:28-50](file://backend/app/main.py#L28-L50)
- [backend/app/main.py:73-90](file://backend/app/main.py#L73-L90)

**Section sources**
- [backend/app/main.py:28-50](file://backend/app/main.py#L28-L50)
- [backend/app/main.py:73-90](file://backend/app/main.py#L73-L90)

### Bot Engine Orchestration
- The engine coordinates scanning, entries, exits, and state broadcasting.
- It integrates exchange adapters, funding monitor, risk manager, and notification subsystems.
- The engine supports start, pause, resume, stop, and emergency close operations.

```mermaid
flowchart TD
Start(["Engine Start"]) --> Init["Initialize Exchanges<br/>and Strategies"]
Init --> Loop{"Running?"}
Loop --> |No| Stop["Stop Task"]
Loop --> |Yes| DailyReset["Daily Profit Reset Check"]
DailyReset --> UpdatePortfolio["Update Portfolio Snapshot"]
UpdatePortfolio --> CheckExits["Check Exit Opportunities"]
CheckExits --> CheckEntries["Scan for Entries"]
CheckEntries --> Broadcast["Broadcast State to Clients"]
Broadcast --> Sleep["Sleep 10s"]
Sleep --> Loop
```

**Diagram sources**
- [backend/app/bot/engine.py:122-164](file://backend/app/bot/engine.py#L122-L164)
- [backend/app/bot/engine.py:192-228](file://backend/app/bot/engine.py#L192-L228)
- [backend/app/bot/engine.py:229-267](file://backend/app/bot/engine.py#L229-L267)

**Section sources**
- [backend/app/bot/engine.py:22-60](file://backend/app/bot/engine.py#L22-L60)
- [backend/app/bot/engine.py:122-164](file://backend/app/bot/engine.py#L122-L164)

### Exchange Interface Contract
- The BaseExchange defines the contract for exchange adapters, including balances, prices, funding rates, leverage, orders, and positions.
- Concrete adapters implement this interface for each exchange.

```mermaid
classDiagram
class BaseExchange {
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
class Position {
+string symbol
+string side
+float quantity
+float entry_price
+float current_price
+float unrealized_pnl
+int leverage
}
class OrderResult {
+bool success
+string order_id
+float filled_quantity
+float filled_price
+string error
}
BaseExchange <|.. DeltaExchange
BaseExchange <|.. CoinSwitchMock
```

**Diagram sources**
- [backend/app/exchanges/base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)

**Section sources**
- [backend/app/exchanges/base.py:11-115](file://backend/app/exchanges/base.py#L11-L115)

### API and WebSocket Endpoints
- REST endpoints expose portfolio, trade history, running trades, and bot controls.
- WebSocket streams real-time updates to the dashboard.

```mermaid
sequenceDiagram
participant Browser as "Dashboard"
participant API as "REST API"
participant WS as "WebSocket"
participant Engine as "BotEngine"
Browser->>API : "GET /api/portfolio, /api/status, /api/running, /api/trades"
API-->>Browser : "JSON snapshots"
Browser->>WS : "Connect ws : //localhost : 8000/api/ws"
WS-->>Browser : "portfolio, status, trades, running_trade"
Browser->>API : "POST /api/bot/start|pause|resume|stop|emergency-close"
API->>Engine : "Dispatch action"
Engine-->>WS : "Broadcast state updates"
```

**Diagram sources**
- [backend/app/api/routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [backend/app/api/routes.py:87-172](file://backend/app/api/routes.py#L87-L172)

**Section sources**
- [backend/app/api/routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [backend/app/api/routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

### Frontend Dashboard Integration
- The React app connects to the backend via REST and WebSocket.
- It renders portfolio, running trades, and trade history, and exposes bot control actions.

```mermaid
sequenceDiagram
participant UI as "React Dashboard"
participant REST as "Backend REST"
participant WS as "Backend WS"
UI->>REST : "GET /api/portfolio"
UI->>REST : "GET /api/status"
UI->>REST : "GET /api/running"
UI->>REST : "GET /api/trades"
UI->>WS : "Connect ws : //localhost : 8000/api/ws"
WS-->>UI : "Real-time updates"
UI->>REST : "POST /api/bot/start|pause|resume|stop|emergency-close"
```

**Diagram sources**
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [frontend/src/App.tsx:111-125](file://frontend/src/App.tsx#L111-L125)
- [frontend/vite.config.ts:6-18](file://frontend/vite.config.ts#L6-L18)

**Section sources**
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [frontend/src/App.tsx:111-125](file://frontend/src/App.tsx#L111-L125)
- [frontend/vite.config.ts:4-19](file://frontend/vite.config.ts#L4-L19)

## Dependency Analysis
Runtime dependencies:
- Backend:
  - FastAPI, Uvicorn, SQLAlchemy (asyncio), aiohttp, httpx, websockets, pydantic, dotenv, aiosqlite.
- Frontend:
  - React, React DOM, Axios, TypeScript, Vite, Tailwind CSS, PostCSS.

Build and runtime images:
- Python 3.11 slim for backend.
- Node 20 Alpine for frontend build; Nginx Alpine for serving.

```mermaid
graph LR
subgraph "Backend Runtime"
Py["Python 3.11"]
FA["FastAPI"]
UV["Uvicorn"]
SA["SQLAlchemy"]
HT["httpx/aiohttp"]
WS["websockets"]
PD["pydantic"]
DE["dotenv"]
SQ["aiosqlite"]
end
subgraph "Frontend Runtime"
NO["Node 20"]
RE["React"]
AX["Axios"]
VI["Vite"]
TW["Tailwind CSS"]
NG["Nginx"]
end
Py --> FA --> UV
FA --> SA
FA --> HT
FA --> WS
Py --> PD
Py --> DE
Py --> SQ
NO --> RE
NO --> AX
NO --> VI
NO --> TW
VI --> NG
```

**Diagram sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/package.json:11-25](file://frontend/package.json#L11-L25)
- [backend/Dockerfile:1](file://backend/Dockerfile#L1)
- [frontend/Dockerfile:2](file://frontend/Dockerfile#L2)

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/package.json:11-25](file://frontend/package.json#L11-L25)
- [backend/Dockerfile:1](file://backend/Dockerfile#L1)
- [frontend/Dockerfile:2](file://frontend/Dockerfile#L2)

## Performance Considerations
- The bot engine sleeps between cycles to limit polling frequency.
- Real-time updates are streamed via WebSocket to reduce polling overhead.
- SQLite is suitable for local development; consider a production-grade database for scale.
- Keep API keys and secrets out of containers; use environment injection via .env or secrets management.

## Troubleshooting Guide
Common issues and resolutions:
- Backend not reachable:
  - Verify port 8000 is free and the backend service is healthy.
  - Confirm the root and health endpoints return expected responses.
- Frontend cannot connect to backend:
  - Ensure the frontend proxy is configured to forward /api and /ws to the backend.
  - Check browser console for CORS-related errors; the backend allows all origins in development.
- No WebSocket updates:
  - Confirm the WebSocket endpoint is reachable and the dashboard connects successfully.
- Bot does not start:
  - Use the dashboard controls to start the bot; ensure the backend initialized the engine.
- Database persistence:
  - Confirm the named volume exists and is mounted to persist data.

Verification steps:
- Health checks: GET / and GET /health
- REST data: /api/portfolio, /api/status, /api/running, /api/trades
- WebSocket: Connect to /api/ws and observe initial state messages

**Section sources**
- [backend/app/main.py:73-90](file://backend/app/main.py#L73-L90)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [frontend/vite.config.ts:6-18](file://frontend/vite.config.ts#L6-L18)
- [docker-compose.yml:17](file://docker-compose.yml#L17)

## Conclusion
You now have a working local deployment of the arbitrage bot with a React dashboard. Use the health checks and dashboard to verify operation, configure environment variables for your exchanges, and start the bot through the UI. For production, harden security, replace SQLite, and integrate real exchange adapters.