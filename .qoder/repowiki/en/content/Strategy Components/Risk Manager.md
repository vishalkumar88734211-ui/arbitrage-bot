# Risk Manager

<cite>
**Referenced Files in This Document**
- [risk_manager.py](file://backend/app/strategy/risk_manager.py)
- [engine.py](file://backend/app/bot/engine.py)
- [arbitrage.py](file://backend/app/strategy/arbitrage.py)
- [funding_monitor.py](file://backend/app/strategy/funding_monitor.py)
- [state.py](file://backend/app/bot/state.py)
- [base.py](file://backend/app/exchanges/base.py)
- [delta_exchange.py](file://backend/app/exchanges/delta_exchange.py)
- [coinswitch_mock.py](file://backend/app/exchanges/coinswitch_mock.py)
- [config.py](file://backend/app/config.py)
- [routes.py](file://backend/app/api/routes.py)
- [telegram.py](file://backend/app/notifications/telegram.py)
- [models.py](file://backend/app/models.py)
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
This document provides comprehensive documentation for the RiskManager component responsible for enforcing pre-trade and in-trade risk controls in the arbitrage trading bot. It covers position sizing controls, safety mechanisms, trade validation logic, capital allocation strategies, leverage controls, partial fill handling, emergency protocols, fail-safe procedures, risk parameter configuration, and integration patterns with other strategy components. It also addresses risk monitoring, real-time risk adjustment, and compliance with risk management policies.

## Project Structure
The RiskManager resides within the strategy layer and coordinates with the bot engine, funding monitor, exchange adapters, and state management. It integrates with the Telegram notifier for emergency alerts and persists trade data for auditability.

```mermaid
graph TB
subgraph "Strategy Layer"
RM["RiskManager<br/>validate_trade, position sizing, partial fill"]
AS["ArbitrageStrategy<br/>scan_opportunities, execute_entry/exit"]
FM["FundingMonitor<br/>entry/exit windows"]
end
subgraph "Bot Engine"
BE["BotEngine<br/>main loop, emergency_close"]
BS["BotState<br/>runtime state, WS broadcasts"]
end
subgraph "Exchanges"
DX["DeltaExchange<br/>REST API"]
CS["CoinSwitchMock<br/>simulated exchange"]
BX["BaseExchange<br/>abstract interface"]
end
subgraph "Notifications"
TN["TelegramNotifier<br/>alerts"]
end
subgraph "Persistence"
DB["Models<br/>Trade, DailySummary"]
end
RM --> DX
RM --> CS
AS --> RM
AS --> FM
BE --> AS
BE --> RM
BE --> TN
BE --> BS
AS --> DB
```

**Diagram sources**
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

**Section sources**
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)

## Core Components
- RiskManager: Validates trades, calculates position size and leverage, enforces capital ratios, checks balances, verifies notional parity, and handles partial fills and emergency closures.
- ArbitrageStrategy: Orchestrates scanning, entry/exit execution, and PnL calculation, integrating RiskManager validations.
- FundingMonitor: Determines entry/exit windows aligned with funding schedules.
- BotEngine: Coordinates the main loop, emergency close, and state updates.
- Exchange Adapters: DeltaExchange and CoinSwitchMock implement BaseExchange for unified trading operations.
- BotState: Central runtime state for portfolio snapshots, active trades, and WebSocket broadcasting.
- TelegramNotifier: Sends alerts for emergency close and trade events.
- Models: Persist trade lifecycle and daily summaries.

**Section sources**
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)
- [arbitrage.py:19-342](file://backend/app/strategy/arbitrage.py#L19-L342)
- [funding_monitor.py:14-157](file://backend/app/strategy/funding_monitor.py#L14-L157)
- [engine.py:22-300](file://backend/app/bot/engine.py#L22-L300)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [base.py:33-115](file://backend/app/exchanges/base.py#L33-L115)
- [delta_exchange.py:22-358](file://backend/app/exchanges/delta_exchange.py#L22-L358)
- [coinswitch_mock.py:20-280](file://backend/app/exchanges/coinswitch_mock.py#L20-L280)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)
- [models.py:19-73](file://backend/app/models.py#L19-L73)

## Architecture Overview
The RiskManager sits at the intersection of pre-trade validation and in-trade safety controls. It collaborates with exchange adapters to compute required margins, validates price differences, and ensures notional parity across exchanges. It also participates in emergency closures and partial fill handling to prevent risk accumulation.

```mermaid
sequenceDiagram
participant Engine as "BotEngine"
participant Strategy as "ArbitrageStrategy"
participant Risk as "RiskManager"
participant Ex1 as "DeltaExchange"
participant Ex2 as "CoinSwitchMock"
participant State as "BotState"
participant Notify as "TelegramNotifier"
Engine->>Strategy : scan_opportunities()
Strategy->>Risk : validate_trade(symbol, delta_price, cs_price)
Risk->>Ex1 : connect()
Risk->>Ex2 : connect()
Risk->>Risk : check_price_difference()
Risk->>Risk : calculate_position_size()
Risk->>Ex1 : get_balance()
Risk->>Ex2 : get_balance()
Risk->>Risk : check_balances()
Risk->>Risk : calculate_quantity()
Risk-->>Strategy : (valid, reason, params)
Strategy->>Ex1 : place_order(...)
Strategy->>Ex2 : place_order(...)
Strategy->>Risk : handle_partial_fill(exchange, symbol, filled_qty, requested_qty)
alt Partial fill detected
Risk->>Ex1 : close_position(symbol)
Risk-->>Strategy : success/failure
end
Strategy-->>Engine : execute_entry() returns trade_info
Engine->>State : update_portfolio()
Engine->>Notify : send_trade_opened()
Engine->>Strategy : execute_exit() at exit window
Strategy->>Ex1 : close_position(symbol)
Strategy->>Ex2 : close_position(symbol)
Strategy-->>Engine : exit_info with PnL
Engine->>Notify : send_trade_closed()
```

**Diagram sources**
- [engine.py:122-300](file://backend/app/bot/engine.py#L122-L300)
- [arbitrage.py:52-342](file://backend/app/strategy/arbitrage.py#L52-L342)
- [risk_manager.py:33-255](file://backend/app/strategy/risk_manager.py#L33-L255)
- [delta_exchange.py:101-358](file://backend/app/exchanges/delta_exchange.py#L101-L358)
- [coinswitch_mock.py:77-280](file://backend/app/exchanges/coinswitch_mock.py#L77-L280)
- [state.py:114-208](file://backend/app/bot/state.py#L114-L208)
- [telegram.py:58-114](file://backend/app/notifications/telegram.py#L58-L114)

## Detailed Component Analysis

### RiskManager
Responsibilities:
- Connectivity checks for both exchanges
- Price difference validation against threshold
- Capital allocation via capital ratio and notional computation
- Margin requirement checks based on leverage
- Notional parity verification across exchanges
- Partial fill handling to avoid imbalance
- Emergency close-all positions across exchanges

Key algorithms:
- Position sizing: desired notional equals total portfolio multiplied by capital ratio, adjusted for fees/slippage, with leverage derived from minimum across exchanges and capped at a safe level.
- Notional matching: computed notional on each side compared within a small tolerance to ensure balanced exposure.
- Partial fill handling: if fill falls below a threshold, the position is closed immediately to prevent residual imbalance.

```mermaid
flowchart TD
Start(["validate_trade(symbol, delta_price, cs_price)"]) --> Conn["check_connectivity()"]
Conn --> ConnOK{"Connected?"}
ConnOK --> |No| FailConn["Return invalid: connectivity error"]
ConnOK --> |Yes| PriceDiff["check_price_difference()"]
PriceDiff --> PassDiff{"Meets threshold?"}
PassDiff --> |No| FailDiff["Return invalid: price diff too low"]
PassDiff --> |Yes| Size["calculate_position_size()"]
Size --> Bal["check_balances(required_notional, leverage)"]
Bal --> BalOK{"Sufficient margin?"}
BalOK --> |No| FailBal["Return invalid: insufficient margin"]
BalOK --> |Yes| Qty["calculate_quantity() for both sides"]
Qty --> NotionalMatch{"Notional within tolerance?"}
NotionalMatch --> |No| FailNotional["Return invalid: notional mismatch"]
NotionalMatch --> |Yes| Params["Build trade_params"]
Params --> Valid["Return valid with trade_params"]
```

**Diagram sources**
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)

**Section sources**
- [risk_manager.py:14-255](file://backend/app/strategy/risk_manager.py#L14-L255)

### Position Sizing Controls
- Capital allocation: desired notional is a fraction of total portfolio value, with a buffer reserved for fees and slippage.
- Leverage selection: minimum leverage across exchanges is used, capped at a conservative maximum.
- Quantity calculation: converts notional to quantity using current market prices.

Integration points:
- Called by RiskManager.validate_trade to derive trade parameters.
- Used by ArbitrageStrategy.execute_entry to place simultaneous orders.

**Section sources**
- [risk_manager.py:98-125](file://backend/app/strategy/risk_manager.py#L98-L125)
- [arbitrage.py:90-188](file://backend/app/strategy/arbitrage.py#L90-L188)

### Safety Mechanisms and Trade Validation Logic
- Connectivity: both exchanges must be reachable and responsive.
- Price difference: enforced via percentage threshold to ensure meaningful arbitrage.
- Balance/margin: required margin computed as notional divided by leverage on each side.
- Notional parity: ensures balanced exposure across exchanges within a small tolerance.

**Section sources**
- [risk_manager.py:33-192](file://backend/app/strategy/risk_manager.py#L33-L192)

### Partial Fill Handling Mechanisms
- Detection: compares filled quantity to requested quantity within a tolerance.
- Action: closes the partial position immediately to avoid residual imbalance.
- Failure handling: logs and returns failure; in broader strategy, triggers emergency closure.

```mermaid
flowchart TD
PFStart(["handle_partial_fill(exchange, symbol, filled_qty, requested_qty)"]) --> CheckTol{"filled_qty >= 0.95 * requested_qty?"}
CheckTol --> |Yes| Accept["Return success: acceptable fill"]
CheckTol --> |No| Close["exchange.close_position(symbol)"]
Close --> CloseOK{"Close success?"}
CloseOK --> |Yes| Success["Return success: partial closed"]
CloseOK --> |No| Fail["Return failure: close failed"]
```

**Diagram sources**
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)

**Section sources**
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)
- [arbitrage.py:151-166](file://backend/app/strategy/arbitrage.py#L151-L166)

### Emergency Protocols and Fail-Safe Procedures
- Emergency close-all: retrieves open positions from both exchanges and attempts to close them.
- State synchronization: clears active trades from BotState upon completion.
- Notifications: sends Telegram alerts indicating success or partial closure with errors.

```mermaid
sequenceDiagram
participant Engine as "BotEngine"
participant Risk as "RiskManager"
participant Ex1 as "DeltaExchange"
participant Ex2 as "CoinSwitchMock"
participant State as "BotState"
participant Notify as "TelegramNotifier"
Engine->>Risk : emergency_close_all()
Risk->>Ex1 : get_open_positions()
Risk->>Ex1 : close_position(symbol)
Risk->>Ex2 : get_open_positions()
Risk->>Ex2 : close_position(symbol)
Risk-->>Engine : (success, message)
Engine->>State : remove_active_trade(symbol)
Engine->>Notify : send emergency close alert
```

**Diagram sources**
- [engine.py:104-120](file://backend/app/bot/engine.py#L104-L120)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)

**Section sources**
- [engine.py:104-120](file://backend/app/bot/engine.py#L104-L120)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)

### Risk Parameter Configuration
- Price difference threshold: minimum percentage difference required for trade validation.
- Capital ratio: fraction of portfolio allocated per trade.
- Funding windows: entry and exit window durations in minutes.

These parameters are loaded from configuration and influence position sizing and timing decisions.

**Section sources**
- [config.py:28-32](file://backend/app/config.py#L28-L32)
- [risk_manager.py:30-31](file://backend/app/strategy/risk_manager.py#L30-L31)

### Risk Monitoring and Real-Time Adjustment
- Portfolio snapshot updates: balances and unrealized PnL are refreshed periodically.
- WebSocket streaming: real-time updates for portfolio, status, running trades, and recent trade history.
- Funding window gating: entry/exit decisions are constrained by funding schedules.

**Section sources**
- [engine.py:165-191](file://backend/app/bot/engine.py#L165-L191)
- [state.py:158-170](file://backend/app/bot/state.py#L158-L170)
- [funding_monitor.py:125-157](file://backend/app/strategy/funding_monitor.py#L125-L157)

### Compliance with Risk Management Policies
- Pre-trade checks enforce strict connectivity, price difference, and margin requirements.
- Notional parity prevents unintended directional bias.
- Partial fill handling mitigates residual risk.
- Emergency close-all provides a hard-stop mechanism aligned with policy-driven risk limits.

**Section sources**
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)

## Dependency Analysis
RiskManager depends on:
- Exchange adapters for connectivity, pricing, leverage, and position management.
- Configuration settings for thresholds and capital allocation.
- BotState for portfolio snapshots and active trade tracking.
- TelegramNotifier for emergency alerts.

```mermaid
graph LR
RM["RiskManager"] --> CFG["Settings"]
RM --> EX1["DeltaExchange"]
RM --> EX2["CoinSwitchMock"]
RM --> ST["BotState"]
RM --> TN["TelegramNotifier"]
AS["ArbitrageStrategy"] --> RM
BE["BotEngine"] --> RM
BE --> AS
BE --> ST
BE --> TN
```

**Diagram sources**
- [risk_manager.py:8-9](file://backend/app/strategy/risk_manager.py#L8-L9)
- [config.py:9-44](file://backend/app/config.py#L9-L44)
- [engine.py:14-17](file://backend/app/bot/engine.py#L14-L17)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)

**Section sources**
- [risk_manager.py:8-9](file://backend/app/strategy/risk_manager.py#L8-L9)
- [engine.py:14-17](file://backend/app/bot/engine.py#L14-L17)
- [state.py:46-208](file://backend/app/bot/state.py#L46-L208)
- [telegram.py:15-114](file://backend/app/notifications/telegram.py#L15-L114)

## Performance Considerations
- Asynchronous exchange calls minimize latency in validation steps.
- Parallelism in simultaneous order placement reduces execution risk.
- Notional tolerance checks prevent unnecessary retries due to minor discrepancies.
- Emergency close-all aggregates close operations to reduce repeated API calls.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Connectivity failures: verify API keys and network reachability; ensure both exchanges report success.
- Insufficient margin: increase capital ratio or reduce leverage; confirm balances reflect available funds.
- Price difference below threshold: adjust threshold or wait for wider spreads; validate pricing sources.
- Notional mismatch: reduce leverage or adjust quantities; ensure both sides compute identical notional within tolerance.
- Partial fills: investigate slippage or liquidity; trigger emergency close if partial handling fails.
- Emergency close errors: review individual exchange responses and retry; confirm positions are closed.

**Section sources**
- [risk_manager.py:33-49](file://backend/app/strategy/risk_manager.py#L33-L49)
- [risk_manager.py:51-70](file://backend/app/strategy/risk_manager.py#L51-L70)
- [risk_manager.py:72-96](file://backend/app/strategy/risk_manager.py#L72-L96)
- [risk_manager.py:173-180](file://backend/app/strategy/risk_manager.py#L173-L180)
- [risk_manager.py:233-255](file://backend/app/strategy/risk_manager.py#L233-L255)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)

## Conclusion
The RiskManager provides robust pre-trade and in-trade controls essential for safe arbitrage execution. Its position sizing, leverage management, notional parity enforcement, partial fill handling, and emergency closure capabilities collectively mitigate risk and support compliance with configured policies. Integration with the BotEngine, FundingMonitor, and state management ensures real-time risk monitoring and responsive fail-safes.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Risk Scenarios and Automated Responses
- Scenario: Connectivity lost on one exchange
  - Response: Pre-trade validation fails; trade skipped; error logged; Telegram alert sent.
- Scenario: Price difference below threshold
  - Response: Opportunity ignored; validation returns reason; no orders placed.
- Scenario: Insufficient margin on one side
  - Response: Validation fails; trade skipped; notify insufficient funds.
- Scenario: Notional mismatch beyond tolerance
  - Response: Validation fails; trade skipped; log mismatch details.
- Scenario: Partial fill on one side
  - Response: RiskManager closes partial position; strategy proceeds with remaining side or cancels; emergency close invoked if both sides partially filled.
- Scenario: Emergency trigger
  - Response: BotEngine pauses state, RiskManager closes all positions, clears active trades, and notifies via Telegram.

**Section sources**
- [risk_manager.py:133-192](file://backend/app/strategy/risk_manager.py#L133-L192)
- [risk_manager.py:194-231](file://backend/app/strategy/risk_manager.py#L194-L231)
- [arbitrage.py:151-166](file://backend/app/strategy/arbitrage.py#L151-L166)
- [engine.py:104-120](file://backend/app/bot/engine.py#L104-L120)

### Integration Patterns with Strategy Components
- RiskManager.validate_trade feeds parameters to ArbitrageStrategy.execute_entry.
- FundingMonitor gates entry/exit timing; RiskManager’s validation complements funding window checks.
- BotEngine coordinates emergency close and state updates; RiskManager executes closure actions.
- TelegramNotifier receives alerts from both RiskManager and BotEngine for transparency.

**Section sources**
- [arbitrage.py:68-88](file://backend/app/strategy/arbitrage.py#L68-L88)
- [funding_monitor.py:125-157](file://backend/app/strategy/funding_monitor.py#L125-L157)
- [engine.py:104-120](file://backend/app/bot/engine.py#L104-L120)
- [telegram.py:58-114](file://backend/app/notifications/telegram.py#L58-L114)