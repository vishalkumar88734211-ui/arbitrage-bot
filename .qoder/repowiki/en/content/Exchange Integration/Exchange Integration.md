# Exchange Integration

<cite>
**Referenced Files in This Document**
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [config.py](file://backend/app/config.py)
- [engine.py](file://backend/app/bot/engine.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [state.py](file://backend/app/bot/state.py)
- [database.py](file://backend/app/database.py)
- [models.py](file://backend/app/models.py)
- [telegram.py](file://backend/app/notifications/telegram.py)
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
10. [Appendices](#appendices)

## Introduction
This document explains the exchange integration architecture for a cryptocurrency funding arbitrage bot. It focuses on the adapter pattern that enables pluggable exchange implementations behind a single abstract interface. The Delta Exchange adapter demonstrates a real-world REST client with authentication and order management. The CoinSwitch mock adapter provides a development/testing facade that simulates market data and order execution. The document covers the abstract base interface, concrete adapters, configuration, risk and funding controls, and best practices for adding new adapters.

## Project Structure
The exchange integration lives under backend/app/exchanges and is orchestrated by the bot engine and strategies. Key areas:
- Exchanges: abstract base and adapters (Delta, CoinSwitch mock)
- Strategies: arbitrage orchestration, risk management, funding monitoring
- Bot engine: main loop, state management, notifications
- Configuration and persistence: settings, database models, notifications
- API surface: FastAPI routes for control and state exposure

```mermaid
graph TB
subgraph "Exchanges"
BE["BaseExchange<br/>abstract interface"]
DX["DeltaExchange<br/>REST client"]
CX["CoinSwitchMock<br/>mock adapter"]
end
subgraph "Strategies"
ARB["ArbitrageStrategy"]
RM["RiskManager"]
FM["FundingMonitor"]
end
subgraph "Bot Engine"
ENG["BotEngine"]
ST["BotState"]
end
subgraph "System"
CFG["Settings"]
DB["Database Models"]
TG["Telegram Notifier"]
API["FastAPI Routes"]
end
ENG --> ARB
ENG --> RM
ENG --> FM
ARB --> BE
RM --> BE
FM --> BE
DX --> BE
CX --> BE
ENG --> ST
ENG --> TG
ENG --> DB
API --> ENG
CFG --> ENG
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:75-194](file://backend/app/api/routes.py#L75-L194)
- [main.py:28-100](file://backend/app/main.py#L28-L100)

**Section sources**
- [main.py:28-100](file://backend/app/main.py#L28-L100)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:75-194](file://backend/app/api/routes.py#L75-L194)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)

## Core Components
- Abstract base interface: Defines the canonical exchange contract for balances, pricing, funding, leverage, order placement, position management, and lifecycle.
- Delta Exchange adapter: Implements the BaseExchange contract using REST with HMAC-SHA256 authentication, caching product IDs, and robust error handling.
- CoinSwitch mock adapter: Provides a deterministic simulation of perpetual futures trading for development and testing, including price offsets, funding cadence, and instant fills with slippage.
- Strategy orchestration: ArbitrageStrategy coordinates scanning, validation, simultaneous order execution, and exit logic; RiskManager enforces thresholds and capital ratios; FundingMonitor determines entry/exit windows.
- Bot engine: Runs the main loop, maintains state, persists trades, and notifies via Telegram.
- Configuration and persistence: Settings define API keys and trading parameters; SQLAlchemy models persist trades and daily summaries.

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)

## Architecture Overview
The system follows an adapter pattern: strategies and the bot engine depend on the BaseExchange interface, enabling interchangeable implementations. DeltaExchange integrates with a live REST API, while CoinSwitchMock provides a testable simulation.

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
-_client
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
+place_order(...) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
+close()
}
class CoinSwitchMock {
-_balance : float
-_positions : dict
-_price_offsets : dict
-_connected : bool
-_order_counter : int
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+place_order(...) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+set_leverage(symbol, leverage) bool
+close()
}
BaseExchange <|-- DeltaExchange
BaseExchange <|-- CoinSwitchMock
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

## Detailed Component Analysis

### Abstract Base Exchange Interface
Defines the canonical contract for exchange adapters:
- Authentication and connectivity verification
- Balance retrieval
- Market data: single and bulk prices, funding rate, next funding time
- Leverage queries and adjustments
- Supported symbol enumeration
- Order placement and position management
- Lifecycle cleanup

```mermaid
flowchart TD
Start(["Call exchange method"]) --> CheckConn["Connectivity check"]
CheckConn --> FetchData["Fetch market/account data"]
FetchData --> Transform["Normalize to unified types"]
Transform --> Return["Return typed result"]
```

**Diagram sources**
- [base.py:39-114](file://backend/app/exchanges/base.py#L39-L114)

**Section sources**
- [base.py:11-115](file://backend/app/exchanges/base.py#L11-L115)

### Delta Exchange Adapter
Key capabilities:
- REST client initialization with API key and JSON content-type headers
- HMAC-SHA256 signature generation using method, timestamp, endpoint, and payload
- Unified request wrapper handling GET/POST/PUT/DELETE with authenticated/unauthenticated modes
- Connectivity verification via user profile endpoint
- Balance retrieval with fallback selection of USDT/USDC/USD or first asset
- Market data: mark price, funding rate, next funding time, supported symbols
- Product ID caching and resolution for perpetual futures
- Leverage adjustment via change margin endpoint
- Order placement mapped to market orders with IOC time-in-force
- Position retrieval and close-position logic
- Graceful client closure

```mermaid
sequenceDiagram
participant Strat as "ArbitrageStrategy"
participant Eng as "BotEngine"
participant DX as "DeltaExchange"
participant API as "Delta REST API"
Strat->>DX : place_order(symbol, side, qty, lev)
DX->>DX : _get_product_id(symbol)
DX->>DX : set_leverage(symbol, lev)
DX->>API : POST /v2/orders (signed)
API-->>DX : {id, state, filled_size, average_fill_price}
DX-->>Strat : OrderResult
Strat->>Eng : record trade and state
```

**Diagram sources**
- [delta_exchange.py:267-307](file://backend/app/exchanges/delta_exchange.py#L267-L307)
- [arbitrage.py:119-149](file://backend/app/strategy/arbitrage.py#L119-L149)

**Section sources**
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [config.py:12-16](file://backend/app/config.py#L12-L16)

### CoinSwitch Mock Adapter
Purpose-built for development and testing:
- Simulated balances reflecting realized and unrealized PnL
- Prices derived from Delta reference plus small random offsets and jitter
- Funding cadence aligned with 8-hour intervals
- Instant order fills with minimal slippage and fixed taker fee
- Position management with entry/exit PnL calculation
- Leverage enforcement against internal caps

```mermaid
flowchart TD
Start(["place_order(symbol, side, qty, lev)"]) --> CheckLev{"Leverage <= cap?"}
CheckLev -- No --> Err["Return OrderResult(error)"]
CheckLev -- Yes --> Price["get_price(symbol)"]
Price --> Slip["Apply slippage"]
Slip --> Margin["Compute required margin"]
Margin --> Bal{"Sufficient balance?"}
Bal -- No --> Err
Bal -- Yes --> Fill["Update positions and balance"]
Fill --> Done(["Return OrderResult(success)"])
```

**Diagram sources**
- [coinswitch_mock.py:147-234](file://backend/app/exchanges/coinswitch_mock.py#L147-L234)

**Section sources**
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

### Strategy Orchestration
- ArbitrageStrategy
  - Identifies common symbols across adapters
  - Compares prices and validates via RiskManager
  - Checks FundingMonitor entry/exit windows
  - Executes simultaneous orders and handles partial fills
  - Calculates PnL and persists trades
- RiskManager
  - Validates connectivity, price differences, and balances
  - Computes notional and leverage, ensuring notional parity
  - Handles emergency close-all and partial-fill mitigation
- FundingMonitor
  - Determines next funding times and entry/exit windows
  - Ensures sufficient time for order execution

```mermaid
sequenceDiagram
participant Eng as "BotEngine"
participant Strat as "ArbitrageStrategy"
participant RM as "RiskManager"
participant FM as "FundingMonitor"
participant DX as "DeltaExchange"
participant CX as "CoinSwitchMock"
Eng->>Strat : scan_opportunities()
Strat->>DX : get_supported_symbols()
Strat->>CX : get_supported_symbols()
Strat->>DX : get_price(symbol)
Strat->>CX : get_price(symbol)
Strat->>RM : validate_trade(symbol, prices)
RM-->>Strat : (valid, params)
Strat->>FM : should_enter(symbol)
FM-->>Strat : (enter, reason)
alt Enter
Strat->>DX : place_order(...)
Strat->>CX : place_order(...)
Strat-->>Eng : trade_info
else Exit
Strat->>DX : close_position(symbol)
Strat->>CX : close_position(symbol)
end
```

**Diagram sources**
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [funding_monitor.py:125-142](file://backend/app/strategy/funding_monitor.py#L125-L142)

**Section sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)

### Bot Engine and State Management
- Initializes adapters and strategy components
- Runs the main loop with scanning, entry, exit, and broadcasting
- Updates portfolio snapshots and tracks daily profit
- Supports start/pause/resume/stop and emergency close
- Integrates with Telegram notifier and WebSocket broadcasts

```mermaid
flowchart TD
Init(["BotEngine.__init__"]) --> Exchanges["Initialize Delta and CoinSwitch"]
Exchanges --> Strategies["Initialize FundingMonitor, RiskManager, ArbitrageStrategy"]
Strategies --> Loop["Main loop: update portfolio -> check exits -> scan entries -> broadcast"]
Loop --> Actions{"User actions?"}
Actions --> |Start/Pause/Resume/Stop| Control["Apply action and notify"]
Actions --> |Emergency Close| EC["Emergency close positions"]
Loop --> Loop
```

**Diagram sources**
- [engine.py:34-163](file://backend/app/bot/engine.py#L34-L163)
- [engine.py:192-267](file://backend/app/bot/engine.py#L192-L267)
- [state.py:114-177](file://backend/app/bot/state.py#L114-L177)

**Section sources**
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)

### Configuration and Persistence
- Settings encapsulate API credentials, trading parameters, and server configuration
- Database models persist trades and daily summaries
- Telegram notifier sends operational and error messages

```mermaid
graph LR
CFG["Settings"] --> ENG["BotEngine"]
ENG --> DB["Trade Models"]
ENG --> TG["Telegram Notifier"]
API["FastAPI Routes"] --> ENG
```

**Diagram sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:75-194](file://backend/app/api/routes.py#L75-L194)

**Section sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:75-194](file://backend/app/api/routes.py#L75-L194)

## Dependency Analysis
- Coupling: Strategies and BotEngine depend on BaseExchange, not concrete implementations, enabling easy substitution.
- External dependencies: DeltaExchange depends on httpx and HMAC signing; TelegramNotifier depends on httpx; SQLAlchemy provides async ORM.
- Circular dependencies: None observed among core modules.

```mermaid
graph TB
ARB["ArbitrageStrategy"] --> BE["BaseExchange"]
RM["RiskManager"] --> BE
FM["FundingMonitor"] --> BE
ENG["BotEngine"] --> ARB
ENG --> RM
ENG --> FM
ENG --> ST["BotState"]
ENG --> DB["Database Models"]
ENG --> TG["Telegram Notifier"]
API["FastAPI Routes"] --> ENG
```

**Diagram sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:75-194](file://backend/app/api/routes.py#L75-L194)

**Section sources**
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [database.py:10-45](file://backend/app/database.py#L10-L45)
- [models.py:10-73](file://backend/app/models.py#L10-L73)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [routes.py:75-194](file://backend/app/api/routes.py#L75-L194)

## Performance Considerations
- Asynchronous I/O: httpx.AsyncClient is used for non-blocking network calls in adapters.
- Parallelism: Simultaneous order placement leverages asyncio.gather for concurrency.
- Caching: DeltaExchange caches product IDs and symbols to reduce repeated lookups.
- Rate limiting: No explicit rate-limiting logic is present in the adapters; consider adding retry/backoff and endpoint quotas if integrating with strict APIs.
- Logging: Extensive logging aids observability; tune log levels in production.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Authentication failures: Verify API keys and secrets in settings; DeltaExchange logs detailed HTTP errors.
- Network errors: Inspect httpx exceptions and timeouts; adjust client timeouts if needed.
- Order failures: Review OrderResult error fields and partial fill handling; emergency close can resolve stuck positions.
- Funding timing: Ensure sufficient time before funding; FundingMonitor provides precise windows.
- Database issues: Confirm async engine configuration and session management; migrations handled on startup.

**Section sources**
- [delta_exchange.py:94-99](file://backend/app/exchanges/delta_exchange.py#L94-L99)
- [delta_exchange.py:134-136](file://backend/app/exchanges/delta_exchange.py#L134-L136)
- [coinswitch_mock.py:232-234](file://backend/app/exchanges/coinswitch_mock.py#L232-L234)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)
- [funding_monitor.py:125-142](file://backend/app/strategy/funding_monitor.py#L125-L142)
- [database.py:16-27](file://backend/app/database.py#L16-L27)

## Conclusion
The adapter pattern cleanly separates exchange-specific logic from orchestration, enabling rapid iteration and safe testing. DeltaExchange offers a production-grade REST client, while CoinSwitchMock accelerates development. Together with robust risk and funding controls, the system supports reliable automated funding arbitrage.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Exchange-Specific Configuration
- Delta Exchange
  - Keys and base URL are configured via settings
  - API endpoints used include user info, wallet balances, tickers, products, and orders
- CoinSwitch
  - Placeholder keys exist for future integration
  - Mock adapter simulates behavior internally

**Section sources**
- [config.py:12-20](file://backend/app/config.py#L12-L20)
- [delta_exchange.py:28-35](file://backend/app/exchanges/delta_exchange.py#L28-L35)

### Rate Limiting Considerations
- Current implementation does not enforce rate limits; introduce throttling, exponential backoff, and circuit breaker patterns if encountering API restrictions.

[No sources needed since this section provides general guidance]

### Error Handling Strategies
- Centralized logging and error propagation through OrderResult and exception wrapping
- Graceful degradation: fallback values for prices and leverage
- Emergency close-all to mitigate risk

**Section sources**
- [delta_exchange.py:134-136](file://backend/app/exchanges/delta_exchange.py#L134-L136)
- [coinswitch_mock.py:232-234](file://backend/app/exchanges/coinswitch_mock.py#L232-L234)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)

### Implementing a New Exchange Adapter
Steps:
1. Subclass BaseExchange and implement all abstract methods
2. Integrate with the exchange’s API (authentication, endpoints, data normalization)
3. Add caching for symbols/product IDs to minimize API calls
4. Implement order placement with proper error/result handling
5. Wire the adapter into BotEngine alongside existing adapters
6. Test with CoinSwitchMock and add unit tests for critical flows

Guidelines:
- Keep data structures consistent (OrderResult, Position)
- Honor exchange-specific constraints (leverage caps, minimum order sizes)
- Log meaningful errors and maintain idempotency where possible
- Respect funding windows and liquidity conditions

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)