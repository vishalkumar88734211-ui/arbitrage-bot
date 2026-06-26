# Deployment and Operations

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/package.json](file://frontend/package.json)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/config.py](file://backend/app/config.py)
- [backend/app/database.py](file://backend/app/database.py)
- [backend/app/api/routes.py](file://backend/app/api/routes.py)
- [backend/app/bot/engine.py](file://backend/app/bot/engine.py)
- [frontend/vite.config.ts](file://frontend/vite.config.ts)
- [frontend/tailwind.config.js](file://frontend/tailwind.config.js)
- [frontend/postcss.config.js](file://frontend/postcss.config.js)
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
This document provides comprehensive deployment and operations guidance for the Crypto Arbitrage Bot project. It covers multi-service orchestration with Docker Compose, container configuration, environment variable management, and production best practices. It also documents the backend Dockerfile (Python 3.11 slim, dependencies, and Uvicorn ASGI server), the frontend Dockerfile (multi-stage Node.js build and Nginx serving), monitoring and logging strategies, scaling considerations, and troubleshooting procedures.

## Project Structure
The project consists of two primary services:
- Backend: FastAPI application exposing REST endpoints and WebSocket streams, with an asynchronous SQLite database and a trading bot engine.
- Frontend: React-based dashboard built with Vite and served via Nginx inside a container.

A shared Docker Compose file defines two containers, a persistent volume for the database, and an internal network for inter-service communication.

```mermaid
graph TB
subgraph "Compose Services"
B["Backend Container<br/>Uvicorn ASGI on 8000/tcp"]
F["Frontend Container<br/>Nginx on 80/tcp"]
end
subgraph "Volumes"
V["Volume 'sqlite-data'<br/>Persistent SQLite data"]
end
subgraph "Network"
N["Network 'arbitrage-net'<br/>bridge"]
end
F --> |"HTTP proxy to /api"| B
F --> |"SPA routing"| F
B --- V
B --- N
F --- N
```

**Diagram sources**
- [docker-compose.yml:3-39](file://docker-compose.yml#L3-L39)

**Section sources**
- [docker-compose.yml:1-40](file://docker-compose.yml#L1-L40)

## Core Components
- Backend service
  - Built from the backend Dockerfile using Python 3.11 slim.
  - Installs system and Python dependencies, copies application code, exposes port 8000, and runs Uvicorn ASGI server.
  - Environment variables are loaded via pydantic-settings from a .env file.
  - Provides REST endpoints and a WebSocket for real-time dashboard updates.
- Frontend service
  - Multi-stage build: Node.js Alpine stage installs dependencies and builds assets, then Nginx Alpine serves the SPA with proxy configuration for /api to the backend.
  - Vite dev server proxies /api and /ws to the backend during local development.
- Shared runtime
  - A named volume persists the SQLite database across container restarts.
  - An internal bridge network enables DNS-based service discovery between frontend and backend.

**Section sources**
- [backend/Dockerfile:1-22](file://backend/Dockerfile#L1-L22)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [backend/app/config.py:9-44](file://backend/app/config.py#L9-L44)
- [backend/app/main.py:16-50](file://backend/app/main.py#L16-L50)
- [backend/app/api/routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)
- [frontend/package.json:1-27](file://frontend/package.json#L1-L27)
- [frontend/vite.config.ts:4-19](file://frontend/vite.config.ts#L4-L19)

## Architecture Overview
The system operates as a two-container application orchestrated by Docker Compose. The frontend Nginx container proxies API requests to the backend and serves the static React application. The backend exposes REST endpoints and a WebSocket for live updates. The database is persisted in a named volume.

```mermaid
graph TB
C["Client Browser"]
subgraph "Frontend"
NGINX["Nginx (80)"]
API["/api proxy -> backend:8000"]
WS["/ws proxy -> backend:8000"]
end
subgraph "Backend"
FASTAPI["FastAPI App"]
UVICORN["Uvicorn ASGI"]
DB["SQLite via aiosqlite"]
end
VOL["Volume 'sqlite-data'"]
C --> NGINX
NGINX --> API
NGINX --> WS
API --> FASTAPI
WS --> FASTAPI
FASTAPI --> DB
DB --- VOL
UVICORN --> FASTAPI
```

**Diagram sources**
- [docker-compose.yml:3-39](file://docker-compose.yml#L3-L39)
- [frontend/Dockerfile:21-35](file://frontend/Dockerfile#L21-L35)
- [backend/Dockerfile:20-21](file://backend/Dockerfile#L20-L21)
- [backend/app/database.py:15-27](file://backend/app/database.py#L15-L27)

## Detailed Component Analysis

### Backend Containerization
- Base image and workdir
  - Uses python:3.11-slim as the base image and sets the working directory to /app.
- System dependencies
  - Installs gcc to support compilation of Python packages requiring C extensions.
- Dependencies
  - Copies requirements.txt and installs Python dependencies with pip, avoiding cache to reduce image size.
- Application code
  - Copies the entire backend application into /app.
- Ports and entrypoint
  - Exposes port 8000 and runs Uvicorn ASGI server pointing to the FastAPI app factory.
- Runtime behavior
  - Uvicorn is configured to bind to 0.0.0.0 and listen on port 8000.

```mermaid
flowchart TD
Start(["Build"]) --> Base["Use python:3.11-slim"]
Base --> Workdir["Set WORKDIR /app"]
Workdir --> SysDeps["Install gcc"]
SysDeps --> CopyReq["Copy requirements.txt"]
CopyReq --> Pip["pip install -r requirements.txt"]
Pip --> CopySrc["Copy application code"]
CopySrc --> Expose["EXPOSE 8000"]
Expose --> Cmd["CMD uvicorn app.main:app ..."]
Cmd --> End(["Container Ready"])
```

**Diagram sources**
- [backend/Dockerfile:1-22](file://backend/Dockerfile#L1-L22)

**Section sources**
- [backend/Dockerfile:1-22](file://backend/Dockerfile#L1-L22)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

### Backend Application Configuration and Lifespan
- Logging
  - Configures logging with a standard format and INFO level at application startup.
- Lifespan
  - Initializes the database and creates the bot engine during startup, and performs cleanup on shutdown.
- CORS
  - Adds CORS middleware allowing all origins; restrict origins in production.
- Health checks
  - Provides GET endpoints for basic and detailed health status.

```mermaid
sequenceDiagram
participant U as "Uvicorn"
participant A as "FastAPI App"
participant L as "lifespan()"
participant D as "init_db()"
participant E as "BotEngine"
U->>A : Start server
A->>L : On startup
L->>D : Initialize database
L->>E : Create bot engine
L-->>A : Ready
A-->>U : Serve requests
U->>A : On shutdown
A->>L : On shutdown
L->>E : Cleanup
L-->>A : Shutdown complete
```

**Diagram sources**
- [backend/app/main.py:28-50](file://backend/app/main.py#L28-L50)
- [backend/app/database.py:30-34](file://backend/app/database.py#L30-L34)
- [backend/app/bot/engine.py:65-103](file://backend/app/bot/engine.py#L65-L103)

**Section sources**
- [backend/app/main.py:16-50](file://backend/app/main.py#L16-L50)
- [backend/app/config.py:9-44](file://backend/app/config.py#L9-L44)
- [backend/app/database.py:15-45](file://backend/app/database.py#L15-L45)

### Backend API Surface
- REST endpoints
  - Portfolio, trade history, running trades, and bot control endpoints.
- WebSocket
  - Real-time updates for portfolio, status, trades, and running trade data.
- Bot engine integration
  - Routes delegate control actions to the BotEngine instance initialized at startup.

```mermaid
sequenceDiagram
participant Client as "Dashboard Client"
participant API as "FastAPI Router"
participant BE as "BotEngine"
participant State as "bot_state"
Client->>API : POST /api/bot/start
API->>BE : start()
BE->>State : start()
API-->>Client : BotActionResponse
Client->>API : GET /api/ws
API->>State : subscribe_ws()
API-->>Client : WebSocket stream
Client->>API : GET /api/portfolio
API-->>Client : PortfolioResponse
```

**Diagram sources**
- [backend/app/api/routes.py:87-172](file://backend/app/api/routes.py#L87-L172)
- [backend/app/bot/engine.py:65-103](file://backend/app/bot/engine.py#L65-L103)
- [backend/app/api/routes.py:177-222](file://backend/app/api/routes.py#L177-L222)

**Section sources**
- [backend/app/api/routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [backend/app/bot/engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)

### Frontend Containerization and Nginx Proxy
- Multi-stage build
  - Stage 1: Node.js Alpine with package installation and build steps.
  - Stage 2: Nginx Alpine serving the built SPA.
- Nginx configuration
  - Serves static assets from /usr/share/nginx/html.
  - Proxies /api requests to backend:8000.
  - Enables SPA fallback routing to index.html.
- Port exposure
  - Exposes port 80 for the web server.

```mermaid
flowchart TD
Dev["Dev Machine"] --> BuildStage["Node.js Build Stage"]
BuildStage --> Dist["dist/ artifacts"]
Dist --> NginxStage["Nginx Serving Stage"]
NginxStage --> Conf["default.conf with /api proxy"]
Conf --> Run["nginx -g daemon off;"]
```

**Diagram sources**
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)

**Section sources**
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)

### Frontend Development Proxy and Build
- Vite dev server
  - Runs on port 3000 with proxy rules for /api and /ws targeting the backend.
- Build scripts
  - Scripts for dev, build, and preview are defined in package.json.
- Styling pipeline
  - Tailwind and PostCSS configured for build-time processing.

```mermaid
flowchart TD
Vite["Vite Dev Server (3000)"] --> ProxyAPI["Proxy /api -> http://localhost:8000"]
Vite --> ProxyWS["Proxy /ws -> ws://localhost:8000"]
Build["npm run build"] --> Dist["dist/"]
```

**Diagram sources**
- [frontend/vite.config.ts:4-19](file://frontend/vite.config.ts#L4-L19)
- [frontend/package.json:6-10](file://frontend/package.json#L6-L10)
- [frontend/tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)
- [frontend/postcss.config.js:1-7](file://frontend/postcss.config.js#L1-L7)

**Section sources**
- [frontend/vite.config.ts:4-19](file://frontend/vite.config.ts#L4-L19)
- [frontend/package.json:1-27](file://frontend/package.json#L1-L27)
- [frontend/tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)
- [frontend/postcss.config.js:1-7](file://frontend/postcss.config.js#L1-L7)

## Dependency Analysis
- Backend dependencies
  - FastAPI, Uvicorn, SQLAlchemy (asyncio), aiosqlite, Pydantic, pydantic-settings, httpx, websockets, python-dotenv, aiohttp.
- Frontend dependencies
  - React, React DOM, Axios, TypeScript, Vite, Tailwind CSS, PostCSS, and related plugins.
- Inter-service dependencies
  - Frontend Nginx proxies /api to backend:8000.
  - Backend listens on 8000 and binds to 0.0.0.0.

```mermaid
graph LR
subgraph "Backend"
R1["requirements.txt"]
M["app/main.py"]
CFG["app/config.py"]
DB["app/database.py"]
API["app/api/routes.py"]
ENG["app/bot/engine.py"]
end
subgraph "Frontend"
P["package.json"]
VCFG["vite.config.ts"]
TCFG["tailwind.config.js"]
PCFG["postcss.config.js"]
FD["frontend/Dockerfile"]
end
R1 --> M
CFG --> M
DB --> M
API --> M
ENG --> API
P --> VCFG
TCFG --> VCFG
PCFG --> VCFG
FD --> API
```

**Diagram sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [backend/app/main.py:16-50](file://backend/app/main.py#L16-L50)
- [backend/app/config.py:9-44](file://backend/app/config.py#L9-L44)
- [backend/app/database.py:15-45](file://backend/app/database.py#L15-L45)
- [backend/app/api/routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [backend/app/bot/engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [frontend/package.json:1-27](file://frontend/package.json#L1-L27)
- [frontend/vite.config.ts:4-19](file://frontend/vite.config.ts#L4-L19)
- [frontend/tailwind.config.js:1-12](file://frontend/tailwind.config.js#L1-L12)
- [frontend/postcss.config.js:1-7](file://frontend/postcss.config.js#L1-L7)
- [frontend/Dockerfile:1-40](file://frontend/Dockerfile#L1-L40)

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/package.json:1-27](file://frontend/package.json#L1-L27)

## Performance Considerations
- Image size and rebuilds
  - Use python:3.11-slim and avoid pip cache to minimize image size.
  - Keep requirements.txt minimal and pinned to versions for reproducible builds.
- Database I/O
  - Asynchronous SQLite reduces blocking; ensure appropriate connection pooling and transaction boundaries.
- Uvicorn workers
  - For single-container deployments, one worker is sufficient; scale horizontally by adding replicas behind a load balancer.
- Frontend delivery
  - Nginx static serving is efficient; enable gzip/HTTP compression at the reverse proxy or CDN layer for production.
- Resource limits
  - Set CPU/memory limits in Compose for predictable scheduling and isolation.
- Logging
  - Use structured logging and external log aggregation (e.g., stdout/stderr to container logs) for centralized observability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Backend does not start or crashes immediately
  - Verify environment variables are present and valid (.env or environment overrides).
  - Confirm DATABASE_URL points to a writable path and that the sqlite-data volume is mounted.
  - Check Uvicorn command arguments and port binding.
- Frontend cannot reach API
  - Ensure /api proxy is configured in Nginx and targets backend:8000.
  - Confirm backend service is healthy and listening on 8000.
- WebSocket disconnects frequently
  - Check keepalive behavior and timeouts; confirm WebSocket route is reachable.
- CORS errors in development
  - Adjust allow_origins in CORS middleware for production domains.
- Health checks fail
  - Use GET /health to inspect bot engine status and readiness.
- Database initialization failures
  - Verify init_db runs during startup and tables are created.
- Emergency close not working
  - Confirm emergency_close is invoked and Telegram notifier is configured.

**Section sources**
- [backend/app/main.py:73-89](file://backend/app/main.py#L73-L89)
- [backend/app/database.py:30-34](file://backend/app/database.py#L30-L34)
- [backend/app/api/routes.py:144-158](file://backend/app/api/routes.py#L144-L158)
- [frontend/Dockerfile:28-35](file://frontend/Dockerfile#L28-L35)

## Conclusion
The project is designed for straightforward containerized deployment with clear separation between the backend API and the frontend dashboard. By leveraging Docker Compose, multi-stage builds, and environment-driven configuration, the system supports reliable local development and production-like environments. Adhering to the best practices outlined here will improve stability, observability, and maintainability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Environment Variables and Settings
- Backend settings are loaded via pydantic-settings from a .env file or environment variables. Key categories include exchange credentials, Telegram notifications, database URL, trading parameters, and server host/port.

**Section sources**
- [backend/app/config.py:9-44](file://backend/app/config.py#L9-L44)

### Production Deployment Checklist
- Define a .env file with secure secrets and production-safe values.
- Replace allow_origins with explicit domains in CORS middleware.
- Use HTTPS termination at a reverse proxy or ingress controller.
- Enable resource limits and health checks in Compose.
- Persist the sqlite-data volume externally if needed.
- Add monitoring and alerting for backend and frontend availability.

[No sources needed since this section provides general guidance]