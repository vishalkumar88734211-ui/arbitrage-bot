# Funding Monitor

<cite>
**Referenced Files in This Document**
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [engine.py](file://backend/app/bot/engine.py)
- [config.py](file://backend/app/config.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [models.py](file://backend/app/models.py)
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
10. [Appendices](#appendices)

## Introduction
This document provides comprehensive technical documentation for the FundingMonitor component, which coordinates time-based trading around funding settlement cycles across multiple exchanges. The component ensures optimal entry and exit timing by detecting funding windows and synchronizing trade execution with exchange funding schedules. It integrates tightly with the broader arbitrage strategy workflow, providing precise timing controls that maximize capture of funding-related price movements while minimizing execution risks.

## Project Structure
The FundingMonitor resides within the strategy layer and interacts with exchange adapters, the bot engine, and configuration settings. The following diagram illustrates the high-level structure and relationships:

```mermaid
graph TB
subgraph "Strategy Layer"
FM[FundingMonitor]
AS[ArbitrageStrategy]
RM[RiskManager]
end
subgraph "Bot Engine"
BE[BotEngine]
BS[BotState]
end
subgraph "Exchanges"
DE[DeltaExchange]
CS[CoinSwitchMock]
BX[BaseExchange]
end
subgraph "Configuration"
CFG[Settings]
end
subgraph "Persistence"
DB[SQLAlchemy Models]
end
BE --> FM
BE --> AS
BE --> RM
BE --> BS
AS --> FM
AS --> RM
FM --> DE
FM --> CS
DE --> BX
CS --> BX
BE --> CFG
AS --> DB
```

**Diagram sources**
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [config.py:9-45](file://backend/app/config.py#L9-L45)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [models.py:19-73](file://backend/app/models.py#L19-L73)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)

**Section sources**
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [config.py:9-45](file://backend/app/config.py#L9-L45)

## Core Components
The FundingMonitor is a specialized coordinator that:
- Aggregates funding settlement times from multiple exchanges
- Computes entry and exit windows relative to funding events
- Validates timing precision and execution readiness
- Provides decision signals for entry/exit to the arbitrage strategy

Key responsibilities include:
- Determining the earliest funding settlement time across exchanges
- Computing entry windows (before funding) and exit windows (after funding)
- Ensuring sufficient time for order execution and confirming readiness
- Returning actionable decisions with reasons for downstream components

**Section sources**
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)

## Architecture Overview
The FundingMonitor participates in a continuous loop orchestrated by the BotEngine. The sequence below shows how funding timing influences the arbitrage workflow:

```mermaid
sequenceDiagram
participant BE as "BotEngine"
participant AS as "ArbitrageStrategy"
participant FM as "FundingMonitor"
participant DE as "DeltaExchange"
participant CS as "CoinSwitchMock"
BE->>AS : scan_opportunities()
AS->>DE : get_price(symbol)
AS->>CS : get_price(symbol)
AS->>FM : should_enter(symbol)
FM->>DE : get_next_funding_time(symbol)
FM->>CS : get_next_funding_time(symbol)
FM-->>AS : should_enter, reason
AS-->>BE : opportunities list
BE->>AS : execute_entry(symbol, params)
AS->>DE : place_order(...)
AS->>CS : place_order(...)
BE->>AS : get_active_trades()
BE->>FM : should_exit(symbol)
FM-->>BE : should_exit, reason
BE->>AS : execute_exit(symbol)
AS->>DE : close_position(symbol)
AS->>CS : close_position(symbol)
```

**Diagram sources**
- [engine.py:192-267](file://backend/app/bot/engine.py#L192-L267)
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [funding_monitor.py:125-157](file://backend/app/strategy/funding_monitor.py#L125-L157)

## Detailed Component Analysis

### FundingMonitor Class
The FundingMonitor encapsulates all funding-related logic and timing computations. It maintains references to exchange adapters and exposes methods for window detection and decision-making.

```mermaid
classDiagram
class FundingMonitor {
-delta : BaseExchange
-coinswitch : BaseExchange
-entry_minutes : int
-exit_minutes : int
-_last_funding_time : Dict[str, datetime]
+get_next_funding_time(symbol) datetime?
+get_all_funding_times(symbols) Dict[str, datetime]
+is_entry_window(symbol) Tuple[bool, int]
+is_exit_window(symbol) Tuple[bool, int]
+get_time_to_funding(symbol) int
+get_time_since_funding(symbol) int
+has_sufficient_entry_time(symbol) bool
+should_enter(symbol) Tuple[bool, str]
+should_exit(symbol) Tuple[bool, str]
}
class BaseExchange {
<<abstract>>
+connect() bool
+get_balance() Dict[str, float]
+get_price(symbol) float
+get_all_prices() Dict[str, float]
+get_funding_rate(symbol) float
+get_next_funding_time(symbol) datetime?
+get_max_leverage(symbol) int
+get_supported_symbols() List[str]
+place_order(symbol, side, quantity, leverage) OrderResult
+close_position(symbol) OrderResult
+get_open_positions() List[Position]
+set_leverage(symbol, leverage) bool
}
FundingMonitor --> BaseExchange : "uses"
```

**Diagram sources**
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)

#### Funding Window Detection Logic
The FundingMonitor defines two critical windows around funding events:
- Entry window: Between T - entry_minutes + 1 minute and T - entry_minutes - 0.5 minutes before funding
- Exit window: Between T + exit_minutes - 1 minute and T + exit_minutes after funding

These windows ensure:
- Orders are placed before funding to capture price impact
- Positions are closed after funding to avoid roll costs
- Sufficient buffer time for order execution and confirmation

```mermaid
flowchart TD
Start([Function Entry]) --> GetFunding["Get next funding time from both exchanges"]
GetFunding --> FundingFound{"Funding time found?"}
FundingFound --> |No| ReturnFalse["Return False, seconds=-1"]
FundingFound --> |Yes| CalcSeconds["Compute seconds until/after funding"]
CalcSeconds --> CheckEntry{"In entry window?"}
CheckEntry --> |Yes| CheckTime{"Has sufficient time?"}
CheckTime --> |No| ReturnReason["Return False with insufficient time reason"]
CheckTime --> |Yes| ReturnTrue["Return True, reason='Entry window active'"]
CheckEntry --> |No| TooEarly{"Too early or window passed?"}
TooEarly --> |Too early| EarlyReason["Return False with 'too early' reason"]
TooEarly --> |Window passed| LateReason["Return False with 'window passed' reason"]
```

**Diagram sources**
- [funding_monitor.py:59-142](file://backend/app/strategy/funding_monitor.py#L59-L142)

#### Timing Precision and Coordination
The component enforces strict timing precision:
- Entry window boundaries use half-minute granularity for safety
- Minimum 2-minute buffer for order execution readiness
- Coordinated funding times from both exchanges to ensure synchronization

**Section sources**
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)

### Integration with Exchange Funding Cycles
The FundingMonitor relies on exchange adapters to provide funding settlement timestamps. The DeltaExchange implementation demonstrates how funding times are retrieved from the exchange API and converted to UTC timestamps.

```mermaid
sequenceDiagram
participant FM as "FundingMonitor"
participant DE as "DeltaExchange"
participant API as "Delta API"
FM->>DE : get_next_funding_time(symbol)
DE->>API : GET /v2/tickers/{product_id}
API-->>DE : JSON with next_funding_realization
DE->>DE : Convert Unix timestamp to datetime UTC
DE-->>FM : Funding time or None
```

**Diagram sources**
- [delta_exchange.py:184-201](file://backend/app/exchanges/delta_exchange.py#L184-L201)
- [funding_monitor.py:38-48](file://backend/app/strategy/funding_monitor.py#L38-L48)

**Section sources**
- [delta_exchange.py:184-201](file://backend/app/exchanges/delta_exchange.py#L184-L201)
- [funding_monitor.py:38-48](file://backend/app/strategy/funding_monitor.py#L38-L48)

### Funding Rate Analysis Algorithms
While the FundingMonitor primarily focuses on settlement timing, it complements the broader arbitrage strategy that incorporates funding rates indirectly through:
- Price difference calculations that reflect funding expectations
- Position sizing that accounts for funding costs
- P&L modeling that includes estimated funding income

The risk manager calculates notional values and leverage allocations that factor in funding rate impacts on overall profitability.

**Section sources**
- [risk_manager.py:98-125](file://backend/app/strategy/risk_manager.py#L98-L125)
- [arbitrage.py:246-286](file://backend/app/strategy/arbitrage.py#L246-L286)

### Entry/Exit Timing Mechanisms
The FundingMonitor provides decision-making capabilities through:
- should_enter(): Validates entry window conditions and execution readiness
- should_exit(): Confirms exit window presence for position closure
- Time utilities: get_time_to_funding(), get_time_since_funding()

These mechanisms integrate with the BotEngine's main loop to orchestrate trade lifecycle management.

**Section sources**
- [funding_monitor.py:125-157](file://backend/app/strategy/funding_monitor.py#L125-L157)
- [engine.py:229-267](file://backend/app/bot/engine.py#L229-L267)

### Window Management Logic
Window management encompasses:
- Multi-symbol funding time aggregation
- Real-time window boundary checking
- Graceful handling of missing funding data
- Reason-based decision reporting for observability

**Section sources**
- [funding_monitor.py:50-57](file://backend/app/strategy/funding_monitor.py#L50-L57)
- [funding_monitor.py:59-99](file://backend/app/strategy/funding_monitor.py#L59-L99)

## Dependency Analysis
The FundingMonitor has minimal direct dependencies, relying on the BaseExchange interface for exchange interactions. Its dependencies form a clean, cohesive layer within the strategy module.

```mermaid
graph TB
FM[FundingMonitor]
BE[BotEngine]
AS[ArbitrageStrategy]
RM[RiskManager]
CFG[Settings]
DE[DeltaExchange]
CS[CoinSwitchMock]
BX[BaseExchange]
BE --> FM
AS --> FM
FM --> DE
FM --> CS
DE --> BX
CS --> BX
BE --> CFG
```

**Diagram sources**
- [funding_monitor.py:9-11](file://backend/app/strategy/funding_monitor.py#L9-L11)
- [engine.py:40-45](file://backend/app/bot/engine.py#L40-L45)
- [arbitrage.py:31-41](file://backend/app/strategy/arbitrage.py#L31-L41)

**Section sources**
- [funding_monitor.py:9-11](file://backend/app/strategy/funding_monitor.py#L9-L11)
- [engine.py:40-45](file://backend/app/bot/engine.py#L40-L45)

## Performance Considerations
- Asynchronous exchange calls minimize blocking during funding time retrieval
- Efficient time calculations use UTC timestamps to avoid timezone conversion overhead
- Window checks operate on cached funding times to reduce redundant API calls
- Integration with asyncio.gather in the arbitrage strategy ensures concurrent order execution

## Troubleshooting Guide
Common issues and resolutions:
- Missing funding times: The component gracefully falls back to single-exchange funding data
- Insufficient execution time: The should_enter() method returns explicit reasons for timing failures
- Window precision: Adjust entry/exit window parameters via configuration settings
- Exchange connectivity: FundingMonitor delegates exchange communication to adapter implementations

**Section sources**
- [funding_monitor.py:46-48](file://backend/app/strategy/funding_monitor.py#L46-L48)
- [funding_monitor.py:134-142](file://backend/app/strategy/funding_monitor.py#L134-L142)

## Conclusion
The FundingMonitor provides robust, time-based coordination for funding arbitrage strategies. By precisely detecting funding windows and synchronizing trade execution across exchanges, it enables consistent capture of funding-related price movements while maintaining strict timing controls. Its clean architecture and integration with the broader bot ecosystem make it a reliable foundation for automated funding arbitrage operations.

## Appendices

### Configuration Parameters
The FundingMonitor reads its timing parameters from application settings:
- FUNDING_ENTRY_WINDOW_MINUTES: Controls entry window duration before funding
- FUNDING_EXIT_WINDOW_MINUTES: Controls exit window duration after funding

These parameters are injected during BotEngine initialization and influence window boundary calculations.

**Section sources**
- [config.py:28-32](file://backend/app/config.py#L28-L32)
- [engine.py:40-45](file://backend/app/bot/engine.py#L40-L45)

### Funding Rate Patterns and Strategies
Optimal timing strategies align with typical funding rate patterns:
- Positive funding rates: Favor earlier entry to capture upward price momentum
- Negative funding rates: Favor later entry to avoid downward pressure
- High volatility periods: Widen windows to accommodate increased price swings
- Market regime changes: Adjust window sizes based on historical funding behavior

### Integration with Arbitrage Strategy Workflow
The FundingMonitor integrates seamlessly with the arbitrage workflow:
- Opportunity filtering occurs before order placement
- Position closure follows exit window detection
- Real-time monitoring ensures timely execution
- Comprehensive logging provides visibility into timing decisions

**Section sources**
- [arbitrage.py:52-88](file://backend/app/strategy/arbitrage.py#L52-L88)
- [engine.py:192-267](file://backend/app/bot/engine.py#L192-L267)