# Project Overview

<cite>
**Referenced Files in This Document**
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/config.py](file://backend/app/config.py)
- [backend/app/bot/engine.py](file://backend/app/bot/engine.py)
- [backend/app/exchanges/delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [backend/app/exchanges/coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [backend/app/strategy/arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [backend/app/strategy/funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [backend/app/strategy/risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [backend/app/api/routes.py](file://backend/app/api/routes.py)
- [backend/app/models.py](file://backend/app/models.py)
- [frontend/src/App.tsx](file://frontend/src/App.tsx)
- [frontend/src/components/ControlPanel.tsx](file://frontend/src/components/ControlPanel.tsx)
- [docker-compose.yml](file://docker-compose.yml)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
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
This project is a Crypto Arbitrage Bot designed to exploit funding rate differences between Delta Exchange and a simulated CoinSwitch perpetual futures market. It automates the detection of mispriced instruments, validates risk parameters, executes simultaneous orders across both exchanges, and monitors positions around funding events. The system provides a React-based dashboard for live monitoring and control, backed by a FastAPI service and containerized with Docker for easy deployment.

Key value propositions:
- Automated, low-latency detection and execution of funding-based arbitrage opportunities
- Real-time portfolio and trade monitoring via a live dashboard
- Built-in risk management and emergency close capabilities
- Telegram notifications for operational and trade events
- Container-first deployment for rapid local and cloud setup

Target audience:
- Crypto traders seeking passive income from funding rate discrepancies
- Developers building or extending automated trading systems
- Quantitative researchers exploring cross-exchange statistical arbitrage

## Project Structure
The repository is organized into three primary areas:
- Backend: FastAPI application, bot engine, exchange adapters, strategies, API routes, models, and configuration
- Frontend: React SPA dashboard with WebSocket streaming and REST endpoints
- DevOps: Docker Compose orchestration and Dockerfiles for backend and frontend

```mermaid
graph TB
subgraph "Backend"
M["main.py<br/>App entry, lifespan, routes"]
CFG["config.py<br/>Settings"]
ENG["bot/engine.py<br/>BotEngine orchestrator"]
API["api/routes.py<br/>REST + WebSocket"]
STRAT_ARB["strategy/arbitrage.py<br/>ArbitrageStrategy"]
STRAT_FM["strategy/funding_monitor.py<br/>FundingMonitor"]
STRAT_RM["strategy/risk_manager.py<br/>RiskManager"]
EX_DELTA["exchanges/delta_exchange.py<br/>DeltaExchange"]
EX_CSM["exchanges/coinswitch_mock.py<br/>CoinSwitchMock"]
MODELS["models.py<br/>ORM models"]
end
subgraph "Frontend"
APP["frontend/src/App.tsx<br/>Dashboard + WebSocket"]
CTRL["frontend/src/components/ControlPanel.tsx<br/>Controls"]
end
subgraph "DevOps"
DC["docker-compose.yml<br/>Compose"]
DF_BE["backend/Dockerfile"]
DF_FE["frontend/Dockerfile"]
end
APP --> API
CTRL --> API
API --> ENG
ENG --> STRAT_ARB
ENG --> STRAT_FM
ENG --> STRAT_RM
STRAT_ARB --> EX_DELTA
STRAT_ARB --> EX_CSM
STRAT_ARB --> MODELS
ENG --> EX_DELTA
ENG --> EX_CSM
M --> API
M --> ENG
M --> CFG
DC --> DF_BE
DC --> DF_FE
```

**Diagram sources**
- [backend/app/main.py:52-81](file://backend/app/main.py#L52-L81)
- [backend/app/api/routes.py:26-82](file://backend/app/api/routes.py#L26-L82)
- [backend/app/bot/engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [backend/app/strategy/arbitrage.py:19-43](file://backend/app/strategy/arbitrage.py#L19-L43)
- [backend/app/strategy/funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [backend/app/strategy/risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [backend/app/exchanges/delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [backend/app/exchanges/coinswitch_mock.py:20-49](file://backend/app/exchanges/coinswitch_mock.py#L20-L49)
- [backend/app/models.py:19-58](file://backend/app/models.py#L19-L58)
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [frontend/src/components/ControlPanel.tsx:12-31](file://frontend/src/components/ControlPanel.tsx#L12-L31)
- [docker-compose.yml:3-32](file://docker-compose.yml#L3-L32)
- [backend/Dockerfile:1-22](file://backend/Dockerfile#L1-L22)
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)

**Section sources**
- [backend/app/main.py:52-81](file://backend/app/main.py#L52-L81)
- [docker-compose.yml:3-32](file://docker-compose.yml#L3-L32)

## Core Components
- Bot Engine: Central asyncio loop that coordinates scanning, entry/exit phases, portfolio updates, notifications, and state broadcasting. It integrates exchange adapters, strategies, and risk controls.
- Exchange Adapters: DeltaExchange (authenticated REST client) and CoinSwitchMock (simulated exchange for development). Both implement a shared interface for price, funding, leverage, balances, orders, and positions.
- Strategies:
  - ArbitrageStrategy: Scans common symbols, validates trades, calculates notional and sizes, executes simultaneous orders, and computes P&L on exit.
  - FundingMonitor: Determines funding windows and gates entry/exit decisions.
  - RiskManager: Validates price differences, enforces capital ratios, checks balances, ensures notional parity, and handles partial fills and emergency close.
- API Layer: FastAPI routes expose REST endpoints for portfolio, trades, running trades, bot status, and bot controls, plus a WebSocket for live dashboard updates.
- Frontend Dashboard: React SPA that fetches initial data via REST and subscribes to WebSocket streams for live updates, with a control panel to start/pause/resume/stop and emergency close.
- Persistence: SQLAlchemy models track trade lifecycle and P&L, persisted in an SQLite database.

Practical example of an arbitrage opportunity:
- Scenario: Delta’s BTCUSDT mark price is slightly below CoinSwitch’s mark price, and funding is about to settle. The bot detects a price difference exceeding the configured threshold, confirms sufficient balance and leverage, and executes simultaneous orders to go long on the cheaper exchange and short on the more expensive one around the funding window. It closes both positions shortly after funding to capture the spread and any funding flows.

**Section sources**
- [backend/app/bot/engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [backend/app/exchanges/delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [backend/app/exchanges/coinswitch_mock.py:20-49](file://backend/app/exchanges/coinswitch_mock.py#L20-L49)
- [backend/app/strategy/arbitrage.py:19-43](file://backend/app/strategy/arbitrage.py#L19-L43)
- [backend/app/strategy/funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [backend/app/strategy/risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [backend/app/api/routes.py:26-82](file://backend/app/api/routes.py#L26-L82)
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)

## Architecture Overview
The system follows a modular, layered architecture:
- Presentation Layer: React dashboard consumes REST and WebSocket endpoints
- API Layer: FastAPI routes manage bot controls, data queries, and real-time streaming
- Orchestration Layer: BotEngine coordinates strategies and adapters
- Strategy Layer: ArbitrageStrategy, FundingMonitor, and RiskManager encapsulate domain logic
- Data Access Layer: SQLAlchemy models and database persistence
- Exchange Abstraction: Unified interface for Delta and CoinSwitch adapters

```mermaid
graph TB
UI["React Dashboard<br/>App.tsx + ControlPanel.tsx"]
REST["FastAPI Routes<br/>routes.py"]
WS["WebSocket Endpoint<br/>routes.py"]
ENGINE["BotEngine<br/>engine.py"]
STRATEGY["ArbitrageStrategy<br/>arbitrage.py"]
FM["FundingMonitor<br/>funding_monitor.py"]
RM["RiskManager<br/>risk_manager.py"]
DELTA["DeltaExchange<br/>delta_exchange.py"]
CSM["CoinSwitchMock<br/>coinswitch_mock.py"]
DB["SQLAlchemy Models<br/>models.py"]
UI --> REST
UI --> WS
REST --> ENGINE
WS --> ENGINE
ENGINE --> STRATEGY
ENGINE --> FM
ENGINE --> RM
STRATEGY --> DELTA
STRATEGY --> CSM
STRATEGY --> DB
ENGINE --> DELTA
ENGINE --> CSM
```

**Diagram sources**
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [frontend/src/components/ControlPanel.tsx:12-31](file://frontend/src/components/ControlPanel.tsx#L12-L31)
- [backend/app/api/routes.py:26-82](file://backend/app/api/routes.py#L26-L82)
- [backend/app/bot/engine.py:22-64](file://backend/app/bot/engine.py#L22-L64)
- [backend/app/strategy/arbitrage.py:19-43](file://backend/app/strategy/arbitrage.py#L19-L43)
- [backend/app/strategy/funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [backend/app/strategy/risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [backend/app/exchanges/delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [backend/app/exchanges/coinswitch_mock.py:20-49](file://backend/app/exchanges/coinswitch_mock.py#L20-L49)
- [backend/app/models.py:19-58](file://backend/app/models.py#L19-L58)

## Detailed Component Analysis

### Bot Engine Orchestration
The BotEngine is the central coordinator. It initializes adapters, strategies, and notifier, then runs a continuous loop that:
- Resets daily profit at UTC midnight
- Skips execution when paused
- Updates portfolio snapshots
- Checks exits for active trades
- Scans for entries and executes them
- Broadcasts state to WebSocket clients

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "FastAPI Routes"
participant BE as "BotEngine"
participant ARB as "ArbitrageStrategy"
participant FM as "FundingMonitor"
participant RM as "RiskManager"
participant DX as "DeltaExchange"
participant CX as "CoinSwitchMock"
FE->>API : "POST /api/bot/start"
API->>BE : "start()"
loop Every 10s
BE->>ARB : "scan_opportunities()"
ARB->>DX : "get_price(symbol)"
ARB->>CX : "get_price(symbol)"
ARB->>RM : "validate_trade(...)"
alt Valid + Entry Window
BE->>ARB : "execute_entry(symbol, params)"
ARB->>DX : "place_order(...)"
ARB->>CX : "place_order(...)"
ARB-->>BE : "trade_info"
BE->>BE : "update state + notify"
end
BE->>FM : "should_exit(symbol)"
alt Should Exit
BE->>ARB : "execute_exit(symbol)"
ARB->>DX : "close_position(symbol)"
ARB->>CX : "close_position(symbol)"
ARB-->>BE : "exit_info + PnL"
BE->>BE : "update state + notify"
end
BE->>BE : "broadcast state"
end
```

**Diagram sources**
- [backend/app/bot/engine.py:65-163](file://backend/app/bot/engine.py#L65-L163)
- [backend/app/strategy/arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [backend/app/strategy/funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)
- [backend/app/strategy/risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [backend/app/exchanges/delta_exchange.py:138-151](file://backend/app/exchanges/delta_exchange.py#L138-L151)
- [backend/app/exchanges/coinswitch_mock.py:94-120](file://backend/app/exchanges/coinswitch_mock.py#L94-L120)

**Section sources**
- [backend/app/bot/engine.py:65-163](file://backend/app/bot/engine.py#L65-L163)

### Exchange Adapters
DeltaExchange implements authenticated REST calls with HMAC signatures and supports perpetual futures data and order placement. CoinSwitchMock simulates a second exchange for development, deriving prices from Delta with offsets and enforcing leverage caps.

```mermaid
classDiagram
class BaseExchange
class DeltaExchange {
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+set_leverage(symbol, leverage) bool
+place_order(symbol, side, qty, lev) OrderResult
+close_position(symbol) OrderResult
+close() void
}
class CoinSwitchMock {
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+set_leverage(symbol, leverage) bool
+place_order(symbol, side, qty, lev) OrderResult
+close_position(symbol) OrderResult
+close() void
}
BaseExchange <|-- DeltaExchange
BaseExchange <|-- CoinSwitchMock
```

**Diagram sources**
- [backend/app/exchanges/delta_exchange.py:22-35](file://backend/app/exchanges/delta_exchange.py#L22-L35)
- [backend/app/exchanges/coinswitch_mock.py:20-49](file://backend/app/exchanges/coinswitch_mock.py#L20-L49)

**Section sources**
- [backend/app/exchanges/delta_exchange.py:101-136](file://backend/app/exchanges/delta_exchange.py#L101-L136)
- [backend/app/exchanges/coinswitch_mock.py:77-92](file://backend/app/exchanges/coinswitch_mock.py#L77-L92)

### Strategy Components
ArbitrageStrategy coordinates scanning, validation, and execution. RiskManager enforces thresholds, capital ratios, and notional parity. FundingMonitor gates entry/exit around funding windows.

```mermaid
flowchart TD
Start(["Scan Opportunities"]) --> GetPrices["Fetch prices from both exchanges"]
GetPrices --> Validate["RiskManager.validate_trade(...)"]
Validate --> Valid{"Valid and threshold met?"}
Valid --> |No| NextSymbol["Next symbol"]
Valid --> |Yes| CheckWindow["FundingMonitor.should_enter(symbol)"]
CheckWindow --> InWindow{"In entry window?"}
InWindow --> |No| NextSymbol
InWindow --> |Yes| Execute["Simultaneous orders on both exchanges"]
Execute --> Record["Persist trade entry"]
Record --> Active["Track active trade"]
Active --> Monitor["Monitor for exit window"]
Monitor --> ExitCheck["FundingMonitor.should_exit(symbol)"]
ExitCheck --> |No| Monitor
ExitCheck --> |Yes| Close["Simultaneous close on both exchanges"]
Close --> PnL["Compute PnL and persist exit"]
PnL --> Done(["Done"])
```

**Diagram sources**
- [backend/app/strategy/arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [backend/app/strategy/risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [backend/app/strategy/funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)

**Section sources**
- [backend/app/strategy/arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [backend/app/strategy/risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [backend/app/strategy/funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)

### API and Dashboard Integration
The API exposes endpoints for portfolio, trades, running trades, bot status, and bot controls. The React dashboard connects via WebSocket for live updates and REST for initial data, and sends control commands to the backend.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant FE as "React App"
participant API as "FastAPI Routes"
participant WS as "WebSocket"
participant BE as "BotEngine"
Browser->>FE : "Open dashboard"
FE->>API : "GET /api/portfolio, /api/status, /api/running, /api/trades"
API-->>FE : "Initial JSON data"
FE->>WS : "Connect ws : //host/api/ws"
WS-->>FE : "portfolio, status, trades, running_trade"
FE->>API : "POST /api/bot/start|pause|resume|emergency-close|stop"
API->>BE : "delegate action"
BE-->>WS : "broadcast state updates"
WS-->>FE : "live updates"
```

**Diagram sources**
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [backend/app/api/routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [backend/app/bot/engine.py:268-280](file://backend/app/bot/engine.py#L268-L280)

**Section sources**
- [backend/app/api/routes.py:41-82](file://backend/app/api/routes.py#L41-L82)
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)

## Dependency Analysis
- Runtime dependencies: FastAPI, httpx, SQLAlchemy, pydantic-settings, asyncio, logging
- Exchange integrations: DeltaExchange uses authenticated REST with HMAC signing; CoinSwitchMock is a local simulation
- Data persistence: SQLite via SQLAlchemy with async sessions
- Communication: REST for state and control; WebSocket for live updates
- Containerization: Separate images for backend and frontend; shared network and volume for SQLite

```mermaid
graph TB
BE["backend/app/main.py"]
CFG["backend/app/config.py"]
API["backend/app/api/routes.py"]
ENG["backend/app/bot/engine.py"]
ARB["backend/app/strategy/arbitrage.py"]
FM["backend/app/strategy/funding_monitor.py"]
RM["backend/app/strategy/risk_manager.py"]
DX["backend/app/exchanges/delta_exchange.py"]
CX["backend/app/exchanges/coinswitch_mock.py"]
DB["backend/app/models.py"]
FE_APP["frontend/src/App.tsx"]
FE_CTRL["frontend/src/components/ControlPanel.tsx"]
DC["docker-compose.yml"]
DF_BE["backend/Dockerfile"]
DF_FE["frontend/Dockerfile"]
BE --> API
BE --> ENG
BE --> CFG
API --> ENG
ENG --> ARB
ENG --> FM
ENG --> RM
ENG --> DX
ENG --> CX
ARB --> DB
FE_APP --> API
FE_APP --> FE_CTRL
DC --> DF_BE
DC --> DF_FE
```

**Diagram sources**
- [backend/app/main.py:11-13](file://backend/app/main.py#L11-L13)
- [backend/app/config.py:9-44](file://backend/app/config.py#L9-L44)
- [backend/app/api/routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [backend/app/bot/engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)
- [backend/app/strategy/arbitrage.py:31-42](file://backend/app/strategy/arbitrage.py#L31-L42)
- [backend/app/strategy/funding_monitor.py:25-36](file://backend/app/strategy/funding_monitor.py#L25-L36)
- [backend/app/strategy/risk_manager.py:27-32](file://backend/app/strategy/risk_manager.py#L27-L32)
- [backend/app/exchanges/delta_exchange.py:28-35](file://backend/app/exchanges/delta_exchange.py#L28-L35)
- [backend/app/exchanges/coinswitch_mock.py:44-49](file://backend/app/exchanges/coinswitch_mock.py#L44-L49)
- [backend/app/models.py:19-58](file://backend/app/models.py#L19-L58)
- [frontend/src/App.tsx:58-108](file://frontend/src/App.tsx#L58-L108)
- [frontend/src/components/ControlPanel.tsx:12-31](file://frontend/src/components/ControlPanel.tsx#L12-L31)
- [docker-compose.yml:3-32](file://docker-compose.yml#L3-L32)
- [backend/Dockerfile:1-22](file://backend/Dockerfile#L1-L22)
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)

**Section sources**
- [backend/app/main.py:11-13](file://backend/app/main.py#L11-L13)
- [backend/app/api/routes.py:26-36](file://backend/app/api/routes.py#L26-L36)
- [docker-compose.yml:3-32](file://docker-compose.yml#L3-L32)

## Performance Considerations
- Asynchronous design: The engine and strategies use asyncio to minimize blocking and maximize throughput across concurrent operations.
- Simultaneous order execution: Uses concurrent calls to reduce latency and improve fill parity.
- Efficient scanning: Limits to common symbols and sorts by largest price difference to prioritize high-impact opportunities.
- Database I/O: Minimizes writes by batching state broadcasts and persisting only at entry/exit transitions.
- Network resilience: Robust error handling and backoff in the main loop; WebSocket keepalive to maintain dashboard liveness.

## Troubleshooting Guide
- Health checks: Use the root and health endpoints to confirm backend readiness and bot status.
- Logs: The backend logs initialization, lifecycle events, and runtime errors; inspect container logs for exceptions.
- WebSocket connectivity: The dashboard indicates live status; if offline, verify backend is running and port 8000 is accessible.
- API endpoints: Confirm routes are registered and reachable; ensure CORS allows the frontend origin.
- Database: Trades and summaries are stored in an SQLite file; verify volume mounts if persistence is required.
- Environment variables: Ensure API keys and tokens are set for exchanges and Telegram; missing values will cause connectivity failures.

**Section sources**
- [backend/app/main.py:73-89](file://backend/app/main.py#L73-L89)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)
- [frontend/src/App.tsx:13-18](file://frontend/src/App.tsx#L13-L18)

## Conclusion
This Crypto Arbitrage Bot provides a robust, modular framework for capturing funding-based spreads across Delta Exchange and CoinSwitch. Its asynchronous engine, strict risk controls, and real-time dashboard enable both hands-on trading and developer extensibility. With Docker support and clear separation of concerns, it is suitable for local experimentation and production deployments.

## Appendices

### System Requirements
- Backend: Python 3.11+, FastAPI, httpx, SQLAlchemy, pydantic-settings
- Frontend: Node.js 20+, npm, Vite, Tailwind CSS
- Deployment: Docker Engine, Docker Compose
- Optional: Telegram Bot token and chat ID for notifications

### Configuration Highlights
- Price difference threshold, capital allocation per trade, funding entry/exit windows
- Exchange credentials and base URLs
- Database URL and server host/port

**Section sources**
- [backend/app/config.py:9-44](file://backend/app/config.py#L9-L44)

### Containerization Overview
- Backend image builds Python dependencies and runs Uvicorn on port 8000
- Frontend image builds static assets and serves via Nginx, proxying API and WebSocket traffic to backend
- Docker Compose defines a shared network, binds ports, mounts SQLite data, and sets restart policies

**Section sources**
- [backend/Dockerfile:1-22](file://backend/Dockerfile#L1-L22)
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)
- [docker-compose.yml:3-32](file://docker-compose.yml#L3-L32)