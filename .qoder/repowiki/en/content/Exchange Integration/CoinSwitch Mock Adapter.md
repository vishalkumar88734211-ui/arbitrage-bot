# CoinSwitch Mock Adapter

<cite>
**Referenced Files in This Document**
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [base.py](file://backend/app/exchanges/base.py)
- [engine.py](file://backend/app/bot/engine.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [state.py](file://backend/app/bot/state.py)
- [config.py](file://backend/app/config.py)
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
This document explains the CoinSwitch mock adapter used for development and testing. It simulates exchange behavior without requiring actual API credentials or network connections. The mock adapter provides realistic market data generation, order execution simulation, and position management. It integrates seamlessly with the rest of the trading system so developers can build, test, and iterate quickly using deterministic and controllable behavior.

Key capabilities:
- Simulated perpetual futures exchange behavior
- Realistic price generation with small offsets and jitter
- Instant order execution with slippage and fees
- Position tracking with unrealized PnL calculation
- Funding rate and settlement time simulation
- Leverage enforcement and balance management

## Project Structure
The CoinSwitch mock adapter lives under the exchanges module and implements the shared exchange interface. It is consumed by the bot engine and strategies to enable end-to-end testing and development.

```mermaid
graph TB
subgraph "Exchanges"
Base["BaseExchange<br/>Interface"]
CS_Mock["CoinSwitchMock<br/>Implementation"]
end
subgraph "Bot Engine"
Engine["BotEngine"]
Strategy["ArbitrageStrategy"]
Funding["FundingMonitor"]
Risk["RiskManager"]
end
subgraph "Runtime State"
State["BotState"]
end
Engine --> Strategy
Engine --> Funding
Engine --> Risk
Strategy --> CS_Mock
Funding --> CS_Mock
Risk --> CS_Mock
Engine --> State
```

**Diagram sources**
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [engine.py:22-52](file://backend/app/bot/engine.py#L22-L52)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)
- [state.py:46-106](file://backend/app/bot/state.py#L46-L106)

**Section sources**
- [coinswitch_mock.py:1-280](file://backend/app/exchanges/coinswitch_mock.py#L1-L280)
- [base.py:1-115](file://backend/app/exchanges/base.py#L1-L115)
- [engine.py:1-300](file://backend/app/bot/engine.py#L1-L300)
- [arbitrage.py:1-342](file://backend/app/strategy/arbitrage.py#L1-L342)
- [funding_monitor.py:1-157](file://backend/app/strategy/funding_monitor.py#L1-L157)
- [risk_manager.py:1-255](file://backend/app/strategy/risk_manager.py#L1-L255)
- [state.py:1-208](file://backend/app/bot/state.py#L1-L208)
- [config.py:1-45](file://backend/app/config.py#L1-L45)
- [main.py:1-100](file://backend/app/main.py#L1-L100)

## Core Components
- CoinSwitchMock: Implements the BaseExchange interface to simulate a perpetual futures exchange. It maintains balances, positions, and generates realistic prices and funding data.
- BaseExchange: Defines the contract that all exchange adapters must implement, including price retrieval, order placement, position management, and funding metadata.
- BotEngine: Orchestrates scanning, entry/exit logic, and state updates. It composes strategies and risk controls around the mock adapter.
- Strategies and Monitors: ArbitrageStrategy coordinates simultaneous orders, FundingMonitor determines entry/exit windows, and RiskManager enforces thresholds and notional matching.

Key configuration options:
- Price volatility: controlled by random offsets and jitter in price generation
- Funding intervals: 8-hour settlement schedule
- Leverage caps: enforced by the mock adapter’s maximum leverage
- Balance and fees: simulated starting balance and 0.05% taker fee

**Section sources**
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [engine.py:22-52](file://backend/app/bot/engine.py#L22-L52)
- [arbitrage.py:19-42](file://backend/app/strategy/arbitrage.py#L19-L42)
- [funding_monitor.py:14-36](file://backend/app/strategy/funding_monitor.py#L14-L36)
- [risk_manager.py:14-32](file://backend/app/strategy/risk_manager.py#L14-L32)

## Architecture Overview
The mock adapter plugs into the same interface as the real exchange, enabling seamless switching between environments. The bot engine initializes both Delta and CoinSwitch adapters, and the strategies coordinate cross-exchange operations.

```mermaid
sequenceDiagram
participant Engine as "BotEngine"
participant Strategy as "ArbitrageStrategy"
participant Funding as "FundingMonitor"
participant Risk as "RiskManager"
participant CS as "CoinSwitchMock"
Engine->>Strategy : scan_opportunities()
Strategy->>CS : get_supported_symbols()
Strategy->>CS : get_price(symbol)
Strategy->>CS : get_all_prices()
Strategy->>CS : get_funding_rate(symbol)
Strategy->>CS : get_next_funding_time(symbol)
Strategy->>CS : get_max_leverage(symbol)
Strategy->>Risk : validate_trade(symbol, delta_price, cs_price)
Risk->>CS : connect()
Risk->>CS : get_balance()
Strategy->>CS : place_order(symbol, side, quantity, leverage)
CS-->>Strategy : OrderResult
Strategy-->>Engine : trade_params
Engine->>Funding : should_exit(symbol)
Funding-->>Engine : should_exit, reason
Engine->>CS : close_position(symbol)
CS-->>Engine : OrderResult
```

**Diagram sources**
- [engine.py:122-163](file://backend/app/bot/engine.py#L122-L163)
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)
- [arbitrage.py:190-244](file://backend/app/strategy/arbitrage.py#L190-L244)
- [funding_monitor.py:125-156](file://backend/app/strategy/funding_monitor.py#L125-L156)
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [coinswitch_mock.py:77-280](file://backend/app/exchanges/coinswitch_mock.py#L77-L280)

## Detailed Component Analysis

### CoinSwitchMock Implementation
The mock adapter implements the BaseExchange interface and encapsulates:
- Balance management: maintains available and total balances, including unrealized PnL
- Price generation: derives from base prices with symbol-specific offsets and small jitter
- Funding simulation: 8-hour funding cadence aligned with perpetual markets
- Order execution: instant fills with slippage and 0.05% taker fee
- Position tracking: long/short positions with entry price, quantity, leverage, and unrealized PnL
- Leverage enforcement: rejects requests exceeding the mock adapter’s maximum leverage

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
+place_order(symbol, side, quantity, leverage) OrderResult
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
+string order_id?
+float filled_quantity
+float filled_price
+string error?
}
class CoinSwitchMock {
-float _balance
-dict~str, Position~ _positions
-dict~str, float~ _price_offsets
-bool _connected
-int _order_counter
+connect() bool
+get_balance() dict
+get_price(symbol) float
+get_all_prices() dict
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() list
+set_leverage(symbol, leverage) bool
+place_order(symbol, side, quantity, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() list
+close()
}
BaseExchange <|-- CoinSwitchMock
CoinSwitchMock --> Position : "manages"
CoinSwitchMock --> OrderResult : "returns"
```

**Diagram sources**
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)

**Section sources**
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [base.py:11-115](file://backend/app/exchanges/base.py#L11-L115)

### Simulated Market Data Generation
- Price derivation: base price per symbol plus a symbol-specific random offset (-0.5% to +0.5%) and small jitter (-0.1% to +0.1%) for realism
- Supported symbols: subset of perpetual pairs aligned with the real exchange
- Funding simulation: next settlement occurs every 8 hours at 00:00, 08:00, or 16:00 UTC
- Funding rate: random rate between -0.01% and +0.03%
- Leverage cap: enforced at 5x for CoinSwitch mock

```mermaid
flowchart TD
Start(["get_price(symbol)"]) --> Base["Lookup base price for symbol"]
Base --> Offset["Generate symbol-specific offset (-0.5% to +0.5%)"]
Offset --> Jitter["Add small jitter (-0.1% to +0.1%)"]
Jitter --> Compute["Compute price = base*(1 + offset + jitter)"]
Compute --> Round["Round to 8 decimals"]
Round --> End(["Return price"])
```

**Diagram sources**
- [coinswitch_mock.py:94-113](file://backend/app/exchanges/coinswitch_mock.py#L94-L113)

**Section sources**
- [coinswitch_mock.py:94-133](file://backend/app/exchanges/coinswitch_mock.py#L94-L133)

### Order Execution Simulation
- Instant fills: orders are filled immediately with small slippage (0.01% to 0.05%) depending on side
- Margin requirement: notional divided by selected leverage
- Balance validation: ensures sufficient funds for margin and fee
- Fees: 0.05% taker fee applied to notional
- Position updates: adds to or reverses existing positions; closes when quantity reduces to zero

```mermaid
sequenceDiagram
participant Strategy as "ArbitrageStrategy"
participant CS as "CoinSwitchMock"
participant State as "BotState"
Strategy->>CS : place_order(symbol, side, quantity, leverage)
CS->>CS : validate leverage
CS->>CS : compute fill price with slippage
CS->>CS : compute margin and fee
CS->>CS : validate balance
alt sufficient funds
CS->>CS : update positions
CS->>CS : deduct fee
CS-->>Strategy : OrderResult(success=true, filled_price, filled_quantity)
Strategy->>State : update portfolio
else insufficient funds
CS-->>Strategy : OrderResult(success=false, error)
end
```

**Diagram sources**
- [coinswitch_mock.py:147-234](file://backend/app/exchanges/coinswitch_mock.py#L147-L234)
- [arbitrage.py:119-149](file://backend/app/strategy/arbitrage.py#L119-L149)
- [engine.py:165-191](file://backend/app/bot/engine.py#L165-L191)

**Section sources**
- [coinswitch_mock.py:147-234](file://backend/app/exchanges/coinswitch_mock.py#L147-L234)
- [arbitrage.py:119-149](file://backend/app/strategy/arbitrage.py#L119-L149)
- [engine.py:165-191](file://backend/app/bot/engine.py#L165-L191)

### Position Management
- Unrealized PnL: recalculated on demand by updating current prices and computing gains/losses
- Position lifecycle: creation, addition to position, reversal, reduction, and closure
- PnL on close: realized PnL computed as difference between exit and entry prices, aggregated into available balance

```mermaid
flowchart TD
Enter(["get_open_positions()"]) --> Update["Update current prices"]
Update --> PnL["Compute unrealized PnL per side"]
PnL --> Return(["Return positions"])
```

**Diagram sources**
- [coinswitch_mock.py:265-275](file://backend/app/exchanges/coinswitch_mock.py#L265-L275)

**Section sources**
- [coinswitch_mock.py:236-263](file://backend/app/exchanges/coinswitch_mock.py#L236-L263)
- [coinswitch_mock.py:265-275](file://backend/app/exchanges/coinswitch_mock.py#L265-L275)

### Funding Simulation
- Settlement cadence: every 8 hours at 00:00, 08:00, or 16:00 UTC
- Funding rate: random rate between -0.01% and +0.03%
- Strategy integration: FundingMonitor uses the earlier of the two exchanges’ funding times to synchronize entry/exit windows

```mermaid
flowchart TD
Now(["Now (UTC)"]) --> Hour["Extract current hour"]
Hour --> Branch{"Hour < 8?"}
Branch --> |Yes| Set8["Next settlement at 08:00 today"]
Branch --> |No| Branch2{"Hour < 16?"}
Branch2 --> |Yes| Set16["Next settlement at 16:00 today"]
Branch2 --> |No| Set08["Next settlement at 08:00 tomorrow"]
Set8 --> Result(["Return next funding time"])
Set16 --> Result
Set08 --> Result
```

**Diagram sources**
- [coinswitch_mock.py:58-75](file://backend/app/exchanges/coinswitch_mock.py#L58-L75)
- [funding_monitor.py:38-48](file://backend/app/strategy/funding_monitor.py#L38-L48)

**Section sources**
- [coinswitch_mock.py:58-75](file://backend/app/exchanges/coinswitch_mock.py#L58-L75)
- [funding_monitor.py:38-48](file://backend/app/strategy/funding_monitor.py#L38-L48)

### Configuration Options
- Trading parameters: price difference threshold, capital allocation ratio, funding entry/exit windows
- Environment variables: API keys placeholders for CoinSwitch and Delta
- Funding windows: configurable entry and exit windows in minutes

These settings influence how often opportunities are detected and when entries/exists occur.

**Section sources**
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [engine.py:40-46](file://backend/app/bot/engine.py#L40-L46)
- [funding_monitor.py:25-36](file://backend/app/strategy/funding_monitor.py#L25-L36)

## Dependency Analysis
The mock adapter depends on the shared BaseExchange interface and is consumed by the bot engine and strategies. It does not depend on external APIs, enabling offline development and testing.

```mermaid
graph TB
CS["CoinSwitchMock"] --> Base["BaseExchange"]
Engine["BotEngine"] --> CS
Strategy["ArbitrageStrategy"] --> CS
Funding["FundingMonitor"] --> CS
Risk["RiskManager"] --> CS
State["BotState"] --> Engine
```

**Diagram sources**
- [coinswitch_mock.py:15](file://backend/app/exchanges/coinswitch_mock.py#L15)
- [engine.py:10-11](file://backend/app/bot/engine.py#L10-L11)
- [arbitrage.py:10](file://backend/app/strategy/arbitrage.py#L10)
- [funding_monitor.py:9](file://backend/app/strategy/funding_monitor.py#L9)
- [risk_manager.py:8](file://backend/app/strategy/risk_manager.py#L8)
- [state.py:15](file://backend/app/bot/state.py#L15)

**Section sources**
- [coinswitch_mock.py:15](file://backend/app/exchanges/coinswitch_mock.py#L15)
- [engine.py:10-11](file://backend/app/bot/engine.py#L10-L11)
- [arbitrage.py:10](file://backend/app/strategy/arbitrage.py#L10)
- [funding_monitor.py:9](file://backend/app/strategy/funding_monitor.py#L9)
- [risk_manager.py:8](file://backend/app/strategy/risk_manager.py#L8)
- [state.py:15](file://backend/app/bot/state.py#L15)

## Performance Considerations
- Deterministic behavior: All randomness is seeded internally; for repeatable tests, consider fixing seeds in test harnesses
- Asynchronous design: Methods are async to support concurrent operations and realistic latency modeling
- Minimal overhead: No network calls; all operations are CPU-bound calculations and memory updates
- Scalability: Suitable for unit and integration tests; for load testing, consider batching and concurrency limits in test scenarios

## Troubleshooting Guide
Common issues and resolutions:
- Insufficient balance: Orders fail when margin exceeds available balance. Increase initial balance or reduce leverage and notional.
- Excessive leverage: Requests above the mock adapter’s maximum leverage are rejected. Reduce leverage to 5x or less.
- Partial fills: If slippage or liquidity constraints cause partial fills, the risk manager closes the partial position to prevent imbalance.
- Funding window mismatches: Ensure both exchanges align on funding times; the monitor uses the earlier funding time to synchronize.

Operational tips:
- Use the bot state to inspect active trades and portfolio snapshots
- Monitor logs for order fills, funding events, and errors
- Adjust configuration thresholds to increase or decrease trade frequency

**Section sources**
- [coinswitch_mock.py:158-180](file://backend/app/exchanges/coinswitch_mock.py#L158-L180)
- [coinswitch_mock.py:139-145](file://backend/app/exchanges/coinswitch_mock.py#L139-L145)
- [risk_manager.py:233-254](file://backend/app/strategy/risk_manager.py#L233-L254)
- [funding_monitor.py:43-48](file://backend/app/strategy/funding_monitor.py#L43-L48)

## Conclusion
The CoinSwitch mock adapter provides a robust, deterministic simulation of a perpetual futures exchange suitable for development, unit testing, and integration testing. It enables realistic cross-exchange arbitrage scenarios without external dependencies, allowing teams to validate strategies, risk controls, and UI dashboards efficiently. By adjusting configuration parameters and leveraging the shared interface, developers can easily switch between mock and production environments.

## Appendices

### Using the Mock Adapter for Testing and Development
- Unit testing: Instantiate the mock adapter and call methods directly to validate order placement, position updates, and balance changes
- Integration testing: Run the bot engine with the mock adapter to exercise the full pipeline, including scanning, entry/exit logic, and state updates
- Development workflows: Use the mock adapter to prototype new features, tune parameters, and debug without risking real funds

### Switching Between Mock and Production
- Replace the mock adapter with the real exchange client in the bot engine initialization
- Ensure environment variables are configured for the real exchange
- Validate connectivity and balances before enabling live trading

**Section sources**
- [engine.py:34-52](file://backend/app/bot/engine.py#L34-L52)
- [config.py:12-20](file://backend/app/config.py#L12-L20)
- [main.py:37-39](file://backend/app/main.py#L37-L39)