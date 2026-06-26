# Delta Exchange Adapter

<cite>
**Referenced Files in This Document**
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [base.py](file://backend/app/exchanges/base.py)
- [config.py](file://backend/app/config.py)
- [engine.py](file://backend/app/bot/engine.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [routes.py](file://backend/app/api/routes.py)
- [main.py](file://backend/app/main.py)
- [database.py](file://backend/app/database.py)
- [models.py](file://backend/app/models.py)
- [requirements.txt](file://backend/requirements.txt)
- [docker-compose.yml](file://docker-compose.yml)
- [Dockerfile](file://backend/Dockerfile)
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
This document provides production-grade documentation for the Delta Exchange adapter used in the arbitrage trading bot. It covers the API client implementation with HMAC authentication, market data retrieval, order placement with leverage controls, position management, error handling, rate limiting considerations, and deployment practices. It also includes examples of connecting to Delta Exchange, retrieving market data, placing simultaneous orders across multiple symbols, and handling partial fills.

## Project Structure
The Delta Exchange adapter is implemented as a concrete exchange adapter that conforms to a shared interface. It integrates with the bot engine, strategies, and API layer to orchestrate automated trading.

```mermaid
graph TB
subgraph "Backend"
EX["DeltaExchange<br/>(delta_exchange.py)"]
BASE["BaseExchange Interface<br/>(base.py)"]
CFG["Settings<br/>(config.py)"]
ENG["BotEngine<br/>(engine.py)"]
STRAT["ArbitrageStrategy<br/>(arbitrage.py)"]
RISK["RiskManager<br/>(risk_manager.py)"]
FUND["FundingMonitor<br/>(funding_monitor.py)"]
API["FastAPI Routes<br/>(routes.py)"]
MAIN["App Entry<br/>(main.py)"]
DB["Database<br/>(database.py, models.py)"]
end
EX --> BASE
ENG --> EX
ENG --> STRAT
ENG --> RISK
ENG --> FUND
STRAT --> EX
RISK --> EX
FUND --> EX
API --> ENG
MAIN --> ENG
MAIN --> DB
CFG --> EX
```

**Diagram sources**
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [main.py:28-100](file://backend/app/main.py#L28-L100)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

**Section sources**
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [main.py:28-100](file://backend/app/main.py#L28-L100)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

## Core Components
- DeltaExchange: Implements the BaseExchange interface for Delta Exchange, providing authenticated REST API access, market data retrieval, leverage management, and order placement.
- BaseExchange: Defines the standardized interface for exchange adapters.
- Settings: Centralized configuration loaded from environment variables, including Delta credentials and base URL.
- BotEngine: Orchestrates scanning, entry/exit phases, and state management.
- Strategies: ArbitrageStrategy coordinates simultaneous order placement and PnL calculation; RiskManager enforces pre-trade checks and partial-fill handling; FundingMonitor determines funding windows.
- API Layer: FastAPI routes expose bot controls and real-time data streaming.
- Database: SQLAlchemy models and async sessions persist trade records.

**Section sources**
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [routes.py:26-222](file://backend/app/api/routes.py#L26-L222)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

## Architecture Overview
The Delta Exchange adapter is invoked by the bot engine through the shared BaseExchange interface. The adapter encapsulates authentication, request signing, and response parsing. Simultaneous order placement is orchestrated by the strategy layer using asyncio.gather to minimize latency and ensure balanced entries.

```mermaid
sequenceDiagram
participant Client as "Dashboard/API Client"
participant API as "FastAPI Routes<br/>(routes.py)"
participant Engine as "BotEngine<br/>(engine.py)"
participant Strat as "ArbitrageStrategy<br/>(arbitrage.py)"
participant Risk as "RiskManager<br/>(risk_manager.py)"
participant Fund as "FundingMonitor<br/>(funding_monitor.py)"
participant Delta as "DeltaExchange<br/>(delta_exchange.py)"
Client->>API : "POST /api/bot/start"
API->>Engine : "start()"
Engine->>Strat : "scan_opportunities()"
Strat->>Delta : "get_supported_symbols()"
Strat->>Delta : "get_price(symbol)"
Strat->>Risk : "validate_trade(symbol, prices)"
Risk-->>Strat : "trade_params"
Strat->>Fund : "should_enter(symbol)"
Fund-->>Strat : "enter_ok"
Strat->>Delta : "place_order(symbol, side, qty, leverage)"
Delta-->>Strat : "OrderResult"
Strat-->>Engine : "execute_entry() -> trade_info"
Engine-->>Client : "BotActionResponse"
```

**Diagram sources**
- [routes.py:87-103](file://backend/app/api/routes.py#L87-L103)
- [engine.py:65-78](file://backend/app/bot/engine.py#L65-L78)
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [funding_monitor.py:125-142](file://backend/app/strategy/funding_monitor.py#L125-L142)
- [delta_exchange.py:267-307](file://backend/app/exchanges/delta_exchange.py#L267-L307)

## Detailed Component Analysis

### DeltaExchange Adapter
The DeltaExchange adapter implements the BaseExchange interface and provides:
- Authentication: HMAC-SHA256 signature generation with timestamp and API key headers.
- Market Data: Mark price, funding rate, next funding time, and supported symbols caching.
- Leverage Management: Per-symbol leverage setting via change margin endpoint.
- Order Placement: Market order with IOC time-in-force and leverage applied prior to order submission.
- Position Management: Open positions retrieval and position closure by placing opposite-side market orders.

Key implementation patterns:
- Asynchronous HTTP client reuse with lazy initialization.
- Product ID caching for symbols to reduce API calls.
- Robust error handling with structured logging and graceful fallbacks.

```mermaid
classDiagram
class BaseExchange {
<<abstract>>
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
}
class DeltaExchange {
-base_url : string
-api_key : string
-api_secret : string
-_client : httpx.AsyncClient?
-_symbols_cache : list
-_product_map : dict
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(symbol, side, qty, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
-_get_client() httpx.AsyncClient
-_sign_request(method, endpoint, payload) dict
-_request(method, endpoint, params?, data?, authenticated?) dict
+close() void
}
BaseExchange <|-- DeltaExchange
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)

**Section sources**
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)

### Authentication and Request Signing
Delta Exchange requires HMAC-SHA256 signatures for authenticated requests. The adapter constructs a signature string from method, timestamp, endpoint, and payload, then attaches signature and timestamp headers alongside the API key.

```mermaid
flowchart TD
Start(["Request Entry"]) --> BuildSig["Build Signature String<br/>method + timestamp + endpoint + payload"]
BuildSig --> HMAC["Compute HMAC-SHA256 with API Secret"]
HMAC --> Headers["Attach Headers:<br/>api-key, signature, timestamp"]
Headers --> Send["Send HTTP Request"]
Send --> Resp{"HTTP Status OK?"}
Resp --> |Yes| Parse["Parse JSON Response"]
Resp --> |No| LogErr["Log Error and Raise"]
Parse --> End(["Return Result"])
LogErr --> End
```

**Diagram sources**
- [delta_exchange.py:49-61](file://backend/app/exchanges/delta_exchange.py#L49-L61)
- [delta_exchange.py:63-100](file://backend/app/exchanges/delta_exchange.py#L63-L100)

**Section sources**
- [delta_exchange.py:49-61](file://backend/app/exchanges/delta_exchange.py#L49-L61)
- [delta_exchange.py:63-100](file://backend/app/exchanges/delta_exchange.py#L63-L100)

### Market Data Retrieval
The adapter retrieves:
- Mark price per symbol using cached product IDs.
- Funding rate and next funding time for perpetual contracts.
- Supported symbols with caching and product ID mapping.

```mermaid
sequenceDiagram
participant Strat as "ArbitrageStrategy"
participant Delta as "DeltaExchange"
participant API as "Delta REST API"
Strat->>Delta : "get_supported_symbols()"
Delta->>API : "GET /v2/products"
API-->>Delta : "Products JSON"
Delta-->>Strat : "Symbols list"
Strat->>Delta : "get_price(symbol)"
Delta->>Delta : "_get_product_id(symbol)"
Delta->>API : "GET /v2/tickers/{product_id}"
API-->>Delta : "Ticker JSON"
Delta-->>Strat : "Mark price"
```

**Diagram sources**
- [delta_exchange.py:219-246](file://backend/app/exchanges/delta_exchange.py#L219-L246)
- [delta_exchange.py:138-152](file://backend/app/exchanges/delta_exchange.py#L138-L152)

**Section sources**
- [delta_exchange.py:138-152](file://backend/app/exchanges/delta_exchange.py#L138-L152)
- [delta_exchange.py:219-246](file://backend/app/exchanges/delta_exchange.py#L219-L246)

### Order Placement and Leverage Controls
Orders are placed as market orders with IOC time-in-force. Leverage is set before order placement to ensure proper margin exposure.

```mermaid
sequenceDiagram
participant Strat as "ArbitrageStrategy"
participant Delta as "DeltaExchange"
participant API as "Delta REST API"
Strat->>Delta : "place_order(symbol, side, qty, leverage)"
Delta->>Delta : "_get_product_id(symbol)"
Delta->>Delta : "set_leverage(symbol, leverage)"
Delta->>API : "POST /v2/positions/change_margin"
API-->>Delta : "OK"
Delta->>API : "POST /v2/orders"
API-->>Delta : "Order JSON"
Delta-->>Strat : "OrderResult"
```

**Diagram sources**
- [delta_exchange.py:267-307](file://backend/app/exchanges/delta_exchange.py#L267-L307)
- [delta_exchange.py:247-266](file://backend/app/exchanges/delta_exchange.py#L247-L266)

**Section sources**
- [delta_exchange.py:267-307](file://backend/app/exchanges/delta_exchange.py#L267-L307)
- [delta_exchange.py:247-266](file://backend/app/exchanges/delta_exchange.py#L247-L266)

### Position Management
Open positions are retrieved and mapped to a standardized Position model. Closing positions is performed by placing an opposite-side market order sized to the current position.

```mermaid
sequenceDiagram
participant Engine as "BotEngine"
participant Strat as "ArbitrageStrategy"
participant Risk as "RiskManager"
participant Delta as "DeltaExchange"
participant API as "Delta REST API"
Engine->>Delta : "get_open_positions()"
Delta->>API : "GET /v2/positions"
API-->>Delta : "Positions JSON"
Delta-->>Engine : "List[Position]"
Engine->>Strat : "get_active_trades()"
Strat->>Delta : "close_position(symbol)"
Delta->>Delta : "get_open_positions()"
Delta->>API : "POST /v2/orders (opposite side)"
API-->>Delta : "Order JSON"
Delta-->>Strat : "OrderResult"
```

**Diagram sources**
- [delta_exchange.py:328-352](file://backend/app/exchanges/delta_exchange.py#L328-L352)
- [delta_exchange.py:308-327](file://backend/app/exchanges/delta_exchange.py#L308-L327)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)

**Section sources**
- [delta_exchange.py:328-352](file://backend/app/exchanges/delta_exchange.py#L328-L352)
- [delta_exchange.py:308-327](file://backend/app/exchanges/delta_exchange.py#L308-L327)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)

### Simultaneous Orders Across Multiple Symbols
The strategy executes simultaneous orders across multiple symbols using asyncio.gather to minimize latency and coordinate entry/exit actions.

```mermaid
sequenceDiagram
participant Strat as "ArbitrageStrategy"
participant Delta as "DeltaExchange"
participant CS as "CoinSwitchMock"
participant API as "Delta REST API"
Strat->>Strat : "scan_opportunities()"
Strat->>Strat : "validate_trade(symbol, prices)"
Strat->>Strat : "execute_entry(symbol, params)"
par Parallel Orders
Strat->>Delta : "place_order(symbol, side, qty, leverage)"
Strat->>CS : "place_order(symbol, side, qty, leverage)"
end
Delta->>API : "POST /v2/orders"
API-->>Delta : "Order JSON"
Delta-->>Strat : "OrderResult"
CS-->>Strat : "OrderResult"
Strat->>Strat : "handle partial fills"
```

**Diagram sources**
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [delta_exchange.py:267-307](file://backend/app/exchanges/delta_exchange.py#L267-L307)

**Section sources**
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [delta_exchange.py:267-307](file://backend/app/exchanges/delta_exchange.py#L267-L307)

### Partial Fill Handling
Partial fills are detected and handled conservatively by closing the partial position to avoid notional mismatches and maintain balanced exposures.

```mermaid
flowchart TD
Start(["Order Executed"]) --> CheckFill{"Filled >= 95% of Requested?"}
CheckFill --> |Yes| Accept["Acceptable Fill"]
CheckFill --> |No| ClosePos["Close Partial Position"]
ClosePos --> CloseOK{"Close Success?"}
CloseOK --> |Yes| Proceed["Proceed with Strategy"]
CloseOK --> |No| Emergency["Emergency Close Both Sides"]
Accept --> End(["Continue"])
Proceed --> End
Emergency --> End
```

**Diagram sources**
- [arbitrage.py:151-167](file://backend/app/strategy/arbitrage.py#L151-L167)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

**Section sources**
- [arbitrage.py:151-167](file://backend/app/strategy/arbitrage.py#L151-L167)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

## Dependency Analysis
The adapter relies on:
- httpx for asynchronous HTTP requests.
- pydantic-settings for typed configuration loading.
- SQLAlchemy for persistence of trade records.

```mermaid
graph TB
DE["DeltaExchange<br/>(delta_exchange.py)"] --> HTTPX["httpx.AsyncClient"]
DE --> CONF["Settings<br/>(config.py)"]
STRAT["ArbitrageStrategy<br/>(arbitrage.py)"] --> DE
RISK["RiskManager<br/>(risk_manager.py)"] --> DE
FUND["FundingMonitor<br/>(funding_monitor.py)"] --> DE
API["FastAPI Routes<br/>(routes.py)"] --> ENGINE["BotEngine<br/>(engine.py)"]
ENGINE --> STRAT
ENGINE --> RISK
ENGINE --> FUND
DB["Database<br/>(database.py, models.py)"] --> API
```

**Diagram sources**
- [delta_exchange.py:14-17](file://backend/app/exchanges/delta_exchange.py#L14-L17)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [arbitrage.py:10-14](file://backend/app/strategy/arbitrage.py#L10-L14)
- [risk_manager.py:8-9](file://backend/app/strategy/risk_manager.py#L8-L9)
- [funding_monitor.py:9](file://backend/app/strategy/funding_monitor.py#L9)
- [routes.py:13-22](file://backend/app/api/routes.py#L13-L22)
- [engine.py:10-16](file://backend/app/bot/engine.py#L10-L16)
- [database.py:5-27](file://backend/app/database.py#L5-L27)
- [models.py:4-7](file://backend/app/models.py#L4-L7)

**Section sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [delta_exchange.py:14-17](file://backend/app/exchanges/delta_exchange.py#L14-L17)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [arbitrage.py:10-14](file://backend/app/strategy/arbitrage.py#L10-L14)
- [risk_manager.py:8-9](file://backend/app/strategy/risk_manager.py#L8-L9)
- [funding_monitor.py:9](file://backend/app/strategy/funding_monitor.py#L9)
- [routes.py:13-22](file://backend/app/api/routes.py#L13-L22)
- [engine.py:10-16](file://backend/app/bot/engine.py#L10-L16)
- [database.py:5-27](file://backend/app/database.py#L5-L27)
- [models.py:4-7](file://backend/app/models.py#L4-L7)

## Performance Considerations
- Asynchronous I/O: httpx.AsyncClient minimizes blocking and enables concurrent operations.
- Request Caching: Symbol-to-product ID mapping reduces repeated API calls for product metadata.
- Batch Operations: Simultaneous order placement via asyncio.gather reduces latency and improves coordination.
- Timeout Configuration: Requests are configured with explicit timeouts to prevent hanging connections.
- Rate Limiting: No explicit rate-limit handling is implemented in the adapter; consider adding retry/backoff and request throttling if encountering rate limits.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication Failures: Verify API key and secret are set in environment variables and base URL is correct.
- HTTP Errors: Inspect logged HTTP status codes and error messages for malformed requests or service issues.
- Connectivity Problems: Confirm network access to the Delta API base URL and firewall rules.
- Partial Fills: The system closes partial positions to avoid imbalances; monitor logs for partial fill warnings.
- Funding Window Mismatches: Ensure both exchanges report funding times consistently; the system uses the earlier funding time to prepare positions.
- Database Persistence: Confirm SQLite database initialization and table creation on startup.

**Section sources**
- [delta_exchange.py:94-99](file://backend/app/exchanges/delta_exchange.py#L94-L99)
- [delta_exchange.py:103-109](file://backend/app/exchanges/delta_exchange.py#L103-L109)
- [arbitrage.py:151-167](file://backend/app/strategy/arbitrage.py#L151-L167)
- [funding_monitor.py:42-48](file://backend/app/strategy/funding_monitor.py#L42-L48)
- [database.py:30-34](file://backend/app/database.py#L30-L34)

## Conclusion
The Delta Exchange adapter provides a robust, production-ready foundation for integrating Delta Exchange into the arbitrage bot. It implements secure authentication, efficient market data retrieval, precise leverage controls, and resilient order and position management. By leveraging asynchronous primitives and coordinated strategy execution, it supports reliable simultaneous trading across multiple symbols while maintaining strict risk controls.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Requirements and Environment Variables
- DELTA_API_KEY: API key for Delta Exchange.
- DELTA_API_SECRET: API secret for HMAC signing.
- DELTA_BASE_URL: Base URL for Delta Exchange API.
- Additional settings influence bot behavior (e.g., thresholds, capital ratios, funding windows).

**Section sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)

### Example Workflows

- Connecting to Delta Exchange:
  - Initialize the adapter and call connect to verify credentials and account access.
  - On success, the adapter logs connection details; otherwise, errors are logged and returned as False.

- Retrieving Market Data:
  - Fetch supported symbols, then retrieve mark prices and funding rates for each symbol.
  - Use cached product IDs to minimize API overhead.

- Placing Simultaneous Orders Across Multiple Symbols:
  - Scan common symbols, validate trades, and execute simultaneous orders on both exchanges.
  - Handle partial fills and emergency closures if necessary.

- Handling Partial Fills:
  - If fills fall below a configured threshold, close the partial position immediately to avoid imbalance.

**Section sources**
- [delta_exchange.py:101-109](file://backend/app/exchanges/delta_exchange.py#L101-L109)
- [delta_exchange.py:138-152](file://backend/app/exchanges/delta_exchange.py#L138-L152)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

### Production Deployment Considerations
- Containerization: Use the provided Dockerfile and docker-compose.yml to build and deploy the backend service.
- Health Checks: Expose a health endpoint and integrate with container orchestration platforms.
- Secrets Management: Store API keys and secrets in environment variables or a secrets manager.
- Logging: Ensure structured logging is enabled for observability and incident response.
- Database Persistence: Confirm persistent storage for SQLite data volume mounts.

**Section sources**
- [docker-compose.yml:1-40](file://docker-compose.yml#L1-L40)
- [Dockerfile:1-22](file://backend/Dockerfile#L1-L22)
- [main.py:73-90](file://backend/app/main.py#L73-L90)
- [database.py:30-34](file://backend/app/database.py#L30-L34)