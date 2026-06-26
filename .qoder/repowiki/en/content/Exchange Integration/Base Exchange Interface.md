# Base Exchange Interface

<cite>
**Referenced Files in This Document**
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [engine.py](file://backend/app/bot/engine.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [config.py](file://backend/app/config.py)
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
This document describes the BaseExchange abstract interface that defines the contract for all exchange adapters in the arbitrage bot. It documents the abstract methods, data classes, and expected behaviors, and provides guidelines for implementing new exchange adapters. The interface enables pluggable exchange integrations for perpetual futures trading, including market data retrieval, order placement, position management, and leverage controls.

## Project Structure
The exchange abstraction resides under backend/app/exchanges and is consumed by the bot engine and strategies.

```mermaid
graph TB
subgraph "Exchanges"
BE["BaseExchange<br/>abstract interface"]
DX["DeltaExchange<br/>REST client"]
CM["CoinSwitchMock<br/>mock adapter"]
end
subgraph "Bot"
ENG["BotEngine<br/>orchestrates trading"]
FM["FundingMonitor<br/>funding windows"]
end
subgraph "Config"
CFG["Settings<br/>environment variables"]
end
BE --> DX
BE --> CM
ENG --> BE
FM --> BE
DX --> CFG
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [engine.py:22-52](file://backend/app/bot/engine.py#L22-L52)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [config.py:9-44](file://backend/app/config.py#L9-L44)

**Section sources**
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [engine.py:10-52](file://backend/app/bot/engine.py#L10-L52)
- [funding_monitor.py:25-36](file://backend/app/strategy/funding_monitor.py#L25-L36)
- [config.py:12-26](file://backend/app/config.py#L12-L26)

## Core Components
This section documents the abstract interface and the data classes used by exchange adapters.

- BaseExchange (abstract)
  - Purpose: Defines the contract that all exchange adapters must implement.
  - Async methods: connect, get_balance, get_price, get_all_prices, get_funding_rate, get_next_funding_time, get_max_leverage, get_supported_symbols, place_order, close_position, get_open_positions, set_leverage.
  - Expected behaviors:
    - Asynchronous operations returning typed results or dataclasses.
    - Graceful fallbacks and error handling patterns demonstrated by implementations.
    - Consistent return types and semantics across implementations.

- Position (dataclass)
  - Attributes:
    - symbol: Trading pair identifier (e.g., "BTCUSDT").
    - side: "long" or "short".
    - quantity: Base quantity of the position.
    - entry_price: Average entry price.
    - current_price: Current mark price.
    - unrealized_pnl: Unrealized profit/loss.
    - leverage: Position leverage.

- OrderResult (dataclass)
  - Attributes:
    - success: Boolean indicating whether the operation succeeded.
    - order_id: Optional order identifier.
    - filled_quantity: Quantity that was filled.
    - filled_price: Average fill price.
    - error: Optional error message.

Implementation examples:
- DeltaExchange: Real REST client with HMAC authentication and robust error handling.
- CoinSwitchMock: Simulated adapter for development and testing with deterministic behavior.

**Section sources**
- [base.py:11-31](file://backend/app/exchanges/base.py#L11-L31)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

## Architecture Overview
The bot engine composes multiple strategies and exchange adapters through the BaseExchange interface. Strategies rely on exchange methods to gather market data, manage funding windows, and execute orders.

```mermaid
sequenceDiagram
participant Engine as "BotEngine"
participant Strategy as "ArbitrageStrategy"
participant Monitor as "FundingMonitor"
participant Delta as "DeltaExchange"
participant CS as "CoinSwitchMock"
Engine->>Strategy : scan_opportunities()
Strategy->>Delta : get_all_prices()
Strategy->>CS : get_all_prices()
Strategy-->>Engine : opportunities
Engine->>Strategy : execute_entry(symbol, params)
Strategy->>Delta : place_order(...)
Strategy->>CS : place_order(...)
Strategy-->>Engine : trade_info
Engine->>Monitor : should_exit(symbol)
Monitor->>Delta : get_next_funding_time(symbol)
Monitor->>CS : get_next_funding_time(symbol)
Monitor-->>Engine : should_exit
Engine->>Strategy : execute_exit(symbol)
Strategy->>Delta : close_position(symbol)
Strategy->>CS : close_position(symbol)
```

**Diagram sources**
- [engine.py:192-226](file://backend/app/bot/engine.py#L192-L226)
- [funding_monitor.py:38-99](file://backend/app/strategy/funding_monitor.py#L38-L99)
- [delta_exchange.py:138-167](file://backend/app/exchanges/delta_exchange.py#L138-L167)
- [coinswitch_mock.py:115-137](file://backend/app/exchanges/coinswitch_mock.py#L115-L137)

## Detailed Component Analysis

### BaseExchange Abstract Interface
The BaseExchange class defines the contract that all exchange adapters must implement. Methods are asynchronous and return either primitive types, dictionaries, lists, or dataclasses. Implementations must honor the documented parameter types and return semantics.

- connect(self) -> bool
  - Purpose: Verify API connectivity and authentication.
  - Behavior: Return True on successful verification; False otherwise.
  - Example implementation patterns:
    - DeltaExchange: Calls authenticated endpoint and logs success/failure.
    - CoinSwitchMock: Logs simulated connection.

- get_balance(self) -> Dict[str, float]
  - Purpose: Retrieve account balances.
  - Returns: Dictionary with keys "available", "total", and "currency".
  - Example implementation patterns:
    - DeltaExchange: Parses wallet balances and selects a suitable currency.
    - CoinSwitchMock: Computes total as balance plus unrealized PnL.

- get_price(self, symbol: str) -> float
  - Purpose: Fetch current market price for a symbol.
  - Returns: Price as float; 0.0 on failure.
  - Example implementation patterns:
    - DeltaExchange: Uses product ID mapping and ticker endpoint.
    - CoinSwitchMock: Derives price from base prices with offsets.

- get_all_prices(self) -> Dict[str, float]
  - Purpose: Fetch prices for all supported perpetual pairs.
  - Returns: Mapping of symbol to price.
  - Example implementation patterns:
    - DeltaExchange: Iterates tickers endpoint.
    - CoinSwitchMock: Iterates supported symbols.

- get_funding_rate(self, symbol: str) -> float
  - Purpose: Retrieve current funding rate for a symbol.
  - Returns: Funding rate as float; 0.0 on failure.
  - Example implementation patterns:
    - DeltaExchange: Reads from ticker response.
    - CoinSwitchMock: Returns random rate within bounds.

- get_next_funding_time(self, symbol: str) -> Optional[datetime]
  - Purpose: Get next funding settlement timestamp.
  - Returns: UTC datetime or None.
  - Example implementation patterns:
    - DeltaExchange: Converts Unix timestamp from ticker.
    - CoinSwitchMock: Calculates next 8-hour settlement.

- get_max_leverage(self, symbol: str) -> int
  - Purpose: Maximum available leverage for a symbol.
  - Returns: Integer leverage; defaults used on failure.
  - Example implementation patterns:
    - DeltaExchange: Reads product metadata.
    - CoinSwitchMock: Returns configured maximum.

- get_supported_symbols(self) -> List[str]
  - Purpose: List of supported perpetual futures symbols.
  - Returns: Non-empty list of symbols.
  - Example implementation patterns:
    - DeltaExchange: Caches product list and symbol-to-ID mapping.
    - CoinSwitchMock: Returns predefined subset.

- place_order(self, symbol: str, side: str, quantity: float, leverage: int) -> OrderResult
  - Purpose: Place a market order.
  - Parameters:
    - symbol: Trading pair identifier.
    - side: "buy" or "sell".
    - quantity: Base quantity.
    - leverage: Target leverage.
  - Returns: OrderResult with success flag, order_id, filled_quantity, filled_price, and optional error.
  - Example implementation patterns:
    - DeltaExchange: Sets leverage, posts order, maps response to OrderResult.
    - CoinSwitchMock: Validates leverage, applies slippage, updates positions, deducts fees.

- close_position(self, symbol: str) -> OrderResult
  - Purpose: Close an existing position by placing an opposite market order.
  - Returns: OrderResult; success with error message if no position exists.
  - Example implementation patterns:
    - DeltaExchange: Retrieves open positions and places opposite-side order.
    - CoinSwitchMock: Identifies position and reverses it.

- get_open_positions(self) -> List[Position]
  - Purpose: Retrieve all currently open positions.
  - Returns: List of Position objects.
  - Example implementation patterns:
    - DeltaExchange: Parses positions endpoint and filters zero-size positions.
    - CoinSwitchMock: Maintains in-memory positions and recalculates unrealized PnL.

- set_leverage(self, symbol: str, leverage: int) -> bool
  - Purpose: Set leverage for a trading pair.
  - Returns: True on success; False otherwise.
  - Example implementation patterns:
    - DeltaExchange: Posts change margin request.
    - CoinSwitchMock: Validates against maximum and logs.

```mermaid
classDiagram
class BaseExchange {
+connect() bool
+get_balance() Dict~str, float~
+get_price(symbol : str) float
+get_all_prices() Dict~str, float~
+get_funding_rate(symbol : str) float
+get_next_funding_time(symbol : str) Optional~datetime~
+get_max_leverage(symbol : str) int
+get_supported_symbols() str[]
+place_order(symbol : str, side : str, quantity : float, leverage : int) OrderResult
+close_position(symbol : str) OrderResult
+get_open_positions() Position[]
+set_leverage(symbol : str, leverage : int) bool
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
class DeltaExchange
class CoinSwitchMock
BaseExchange <|-- DeltaExchange
BaseExchange <|-- CoinSwitchMock
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:101-352](file://backend/app/exchanges/delta_exchange.py#L101-L352)
- [coinswitch_mock.py:77-275](file://backend/app/exchanges/coinswitch_mock.py#L77-L275)

### Implementation Guidelines for New Exchange Adapters
To add a new exchange adapter:
- Create a new class that inherits from BaseExchange.
- Implement all abstract methods with async signatures.
- Honor parameter types and return semantics:
  - Use float for prices and quantities.
  - Use int for leverage and counts.
  - Use Optional[datetime] for timestamps.
  - Use List[str] for symbol lists.
  - Use Dict[str, float] for price maps.
  - Return OrderResult consistently for order operations.
- Manage authentication and rate limits according to the exchange’s API.
- Cache frequently accessed data (e.g., symbols, product IDs) to reduce API calls.
- Log meaningful errors and handle exceptions gracefully.
- Ensure set_leverage precedes order placement when required by the exchange.
- Validate inputs (e.g., symbol support, leverage limits) and return appropriate OrderResult.error messages.

Best practices:
- Keep error handling consistent with existing implementations.
- Normalize symbol identifiers and leverage limits to match the bot’s expectations.
- Provide deterministic behavior for mocks to simplify testing.
- Respect funding windows and liquidity constraints when placing orders.

**Section sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:36-47](file://backend/app/exchanges/delta_exchange.py#L36-L47)
- [coinswitch_mock.py:139-145](file://backend/app/exchanges/coinswitch_mock.py#L139-L145)

### Funding Window Coordination
Strategies coordinate entry and exit around funding events by querying both exchanges’ funding times and computing windows.

```mermaid
flowchart TD
Start(["Start"]) --> GetTimes["Get next funding time from both exchanges"]
GetTimes --> Compare{"Both times available?"}
Compare --> |Yes| Earliest["Take earlier time"]
Compare --> |No| UseOne["Use whichever is available"]
Earliest --> ComputeWindows["Compute entry and exit windows"]
UseOne --> ComputeWindows
ComputeWindows --> CheckEntry["Check entry window"]
CheckEntry --> EntryOK{"Entry window active?"}
EntryOK --> |Yes| Enter["Proceed to entry"]
EntryOK --> |No| Wait["Wait or skip"]
Enter --> PlaceOrders["Place orders on both sides"]
PlaceOrders --> Monitor["Monitor until exit window"]
Monitor --> ExitOK{"Exit window active?"}
ExitOK --> |Yes| Close["Close positions"]
ExitOK --> |No| Monitor
Close --> End(["End"])
Wait --> End
```

**Diagram sources**
- [funding_monitor.py:38-99](file://backend/app/strategy/funding_monitor.py#L38-L99)
- [engine.py:192-226](file://backend/app/bot/engine.py#L192-L226)

**Section sources**
- [funding_monitor.py:38-157](file://backend/app/strategy/funding_monitor.py#L38-L157)
- [engine.py:192-226](file://backend/app/bot/engine.py#L192-L226)

## Dependency Analysis
The bot engine depends on exchange adapters through the BaseExchange interface. Strategies depend on exchange methods for market data and funding windows.

```mermaid
graph LR
Engine["BotEngine"] --> Delta["DeltaExchange"]
Engine --> CS["CoinSwitchMock"]
Strategy["ArbitrageStrategy"] --> Delta
Strategy --> CS
Monitor["FundingMonitor"] --> Delta
Monitor --> CS
Delta --> Config["Settings"]
```

**Diagram sources**
- [engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)
- [funding_monitor.py:25-36](file://backend/app/strategy/funding_monitor.py#L25-L36)
- [delta_exchange.py:28-35](file://backend/app/exchanges/delta_exchange.py#L28-L35)
- [config.py:12-26](file://backend/app/config.py#L12-L26)

**Section sources**
- [engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)
- [funding_monitor.py:25-36](file://backend/app/strategy/funding_monitor.py#L25-L36)
- [delta_exchange.py:28-35](file://backend/app/exchanges/delta_exchange.py#L28-L35)
- [config.py:12-26](file://backend/app/config.py#L12-L26)

## Performance Considerations
- Minimize redundant API calls by caching symbol lists and product mappings.
- Batch operations where possible (e.g., fetching all prices in one call).
- Use timeouts and retry policies for external APIs.
- Avoid blocking operations; keep all exchange interactions asynchronous.
- Limit concurrent order placements to prevent rate limiting.

## Troubleshooting Guide
Common issues and resolutions:
- Authentication failures:
  - Verify API keys and secrets are configured correctly.
  - Check network connectivity and proxy settings.
- Rate limiting:
  - Implement backoff and retry logic.
  - Reduce request frequency or batch requests.
- Invalid symbols or leverage:
  - Validate inputs against get_supported_symbols() and get_max_leverage().
  - Return OrderResult with error messages for invalid requests.
- Funding window mismatches:
  - Use the earlier funding time to ensure readiness on both sides.
  - Ensure sufficient time remains before funding to place orders.

**Section sources**
- [delta_exchange.py:94-99](file://backend/app/exchanges/delta_exchange.py#L94-L99)
- [coinswitch_mock.py:159-163](file://backend/app/exchanges/coinswitch_mock.py#L159-L163)
- [funding_monitor.py:43-48](file://backend/app/strategy/funding_monitor.py#L43-L48)

## Conclusion
The BaseExchange interface provides a consistent contract enabling interchangeable exchange adapters. By adhering to the documented method signatures, return types, and error-handling patterns, developers can implement new adapters that integrate seamlessly with the bot engine and strategies. The provided implementations demonstrate best practices for authentication, caching, and robust error handling.