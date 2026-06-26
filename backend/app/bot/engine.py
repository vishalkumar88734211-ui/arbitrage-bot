"""
Bot Engine - Main asyncio event loop orchestrating the arbitrage trading bot.
Coordinates scanning, entry, exit, and monitoring phases.
"""
import asyncio
import logging
from typing import Optional
from datetime import datetime, timezone

from app.exchanges.delta_exchange import DeltaExchange
from app.exchanges.coinswitch_simulator import CoinSwitchPro  # Using simulator until API credentials are verified
from app.strategy.funding_monitor import FundingMonitor
from app.strategy.arbitrage import ArbitrageStrategy
from app.strategy.risk_manager import RiskManager
from app.bot.state import bot_state, BotStatus, ActiveTradeInfo
from app.notifications.telegram import TelegramNotifier
from app.config import settings

logger = logging.getLogger(__name__)


class BotEngine:
    """
    Main bot engine that runs the arbitrage strategy loop.

    Lifecycle:
    1. SCANNING: Monitor prices and funding windows
    2. ENTRY_PENDING: At T-5min, validate and place orders
    3. IN_POSITION: Positions open, monitor for exit
    4. EXIT_PENDING: At T+5min, close positions
    5. Back to SCANNING
    """

    def __init__(self):
        # Initialize production exchange clients
        self.delta = DeltaExchange()  # Delta India (USD)
        self.coinswitch = CoinSwitchPro()  # CoinSwitch PRO (INR)

        # Initialize strategy components
        self.funding_monitor = FundingMonitor(
            self.delta,
            self.coinswitch,
            entry_minutes=settings.FUNDING_ENTRY_WINDOW_MINUTES,
            exit_minutes=settings.FUNDING_EXIT_WINDOW_MINUTES,
        )
        self.risk_manager = RiskManager(self.delta, self.coinswitch)
        self.strategy = ArbitrageStrategy(
            self.delta,
            self.coinswitch,
            self.funding_monitor,
            self.risk_manager,
        )

        # Notifications
        self.notifier = TelegramNotifier()

        # Engine task reference
        self._task: Optional[asyncio.Task] = None
        self._running = False

        # Daily profit tracking
        self._daily_profit = 0.0
        self._last_daily_reset = datetime.now(tz=timezone.utc).date()

    async def start(self):
        """Start the bot engine loop."""
        if self._running:
            logger.warning("Bot engine already running")
            return

        self._running = True
        bot_state.start()
        self._task = asyncio.create_task(self._main_loop())
        logger.info("Bot engine started")

        # Notify via Telegram
        await self.notifier.send_message("Bot started - Arbitrage trading active")

    async def pause(self):
        """Pause the bot engine (keeps loop alive but skips execution)."""
        bot_state.pause()
        logger.info("Bot engine paused")
        await self.notifier.send_message("Bot paused")

    async def resume(self):
        """Resume the bot engine from paused state."""
        bot_state.resume()
        logger.info("Bot engine resumed")
        await self.notifier.send_message("Bot resumed")

    async def stop(self):
        """Stop the bot engine completely."""
        self._running = False
        bot_state.stop()
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Bot engine stopped")
        await self.notifier.send_message("Bot stopped")

    async def emergency_close(self):
        """Emergency close all positions on both exchanges."""
        logger.warning("EMERGENCY CLOSE initiated")
        bot_state.pause()

        success, msg = await self.risk_manager.emergency_close_all()

        # Clear active trades from state
        for symbol in list(bot_state.active_trades.keys()):
            bot_state.remove_active_trade(symbol)

        if success:
            await self.notifier.send_message(f"EMERGENCY CLOSE: All positions closed successfully")
        else:
            await self.notifier.send_message(f"EMERGENCY CLOSE: Issues - {msg}")

        return success, msg

    async def _main_loop(self):
        """
        Main bot loop - runs continuously while bot is active.
        Scans for opportunities, manages entry/exit timing.
        """
        logger.info("Main loop started")

        while self._running:
            try:
                # Reset daily profit tracker at midnight UTC
                await self._check_daily_reset()

                # Skip if paused
                if bot_state.status == BotStatus.PAUSED:
                    await asyncio.sleep(5)
                    continue

                # Update portfolio snapshot
                await self._update_portfolio()

                # Phase 1: Check for exit opportunities on active trades
                await self._check_exits()

                # Phase 2: Scan for new entry opportunities
                await self._check_entries()

                # Broadcast state update to WebSocket clients
                await self._broadcast_state()

                # Sleep between scan cycles (10 seconds)
                await asyncio.sleep(10)

            except asyncio.CancelledError:
                logger.info("Main loop cancelled")
                break
            except Exception as e:
                logger.error(f"Main loop error: {e}", exc_info=True)
                bot_state.last_error = str(e)
                await self.notifier.send_error(f"Bot error: {e}")
                await asyncio.sleep(30)  # Back off on error

        logger.info("Main loop exited")

    async def _update_portfolio(self):
        """Fetch and update portfolio balances from both exchanges."""
        try:
            delta_bal = await self.delta.get_balance()
            cs_bal = await self.coinswitch.get_balance()

            # Calculate unrealized PnL from active positions
            unrealized_pnl = 0.0
            for symbol, trade in self.strategy.get_active_trades().items():
                delta_positions = await self.delta.get_open_positions()
                cs_positions = await self.coinswitch.get_open_positions()
                for pos in delta_positions:
                    if pos.symbol == symbol:
                        unrealized_pnl += pos.unrealized_pnl
                for pos in cs_positions:
                    if pos.symbol == symbol:
                        unrealized_pnl += pos.unrealized_pnl

            bot_state.update_portfolio(
                delta_balance=delta_bal.get("total", 0),
                coinswitch_balance=cs_bal.get("total", 0),
                current_pnl=unrealized_pnl,
                today_profit=self._daily_profit,
            )
        except Exception as e:
            logger.error(f"Portfolio update error: {e}")

    async def _check_entries(self):
        """Scan for and execute entry opportunities."""
        try:
            opportunities = await self.strategy.scan_opportunities()

            for symbol, spread_percent, direction, params in opportunities:
                # Skip if already have an active trade on this symbol
                if self.strategy.has_active_trade(symbol):
                    continue

                # Execute entry
                logger.info(f"Entry opportunity: {symbol} spread={spread_percent:.4f}%")
                trade_info = await self.strategy.execute_entry(symbol, params)

                if trade_info:
                    # Update state
                    active_info = ActiveTradeInfo(
                        coin=symbol,
                        delta_side=trade_info["delta_side"],
                        coinswitch_side=trade_info["cs_side"],
                        notional_value=trade_info["notional_inr"],
                        leverage=trade_info["leverage"],
                        entry_time=trade_info["entry_time"],
                    )
                    bot_state.set_active_trade(symbol, active_info)

                    # Notify
                    await self.notifier.send_trade_opened(
                        symbol=symbol,
                        direction=direction,
                        spread_percent=spread_percent,
                        leverage=trade_info["leverage"],
                        notional_inr=trade_info["notional_inr"],
                    )
        except Exception as e:
            logger.error(f"Entry check error: {e}", exc_info=True)

    async def _check_exits(self):
        """Check active trades and execute exits when in exit window."""
        active_trades = self.strategy.get_active_trades()

        for symbol in list(active_trades.keys()):
            try:
                should_exit, reason = await self.funding_monitor.should_exit(symbol)

                if should_exit:
                    logger.info(f"Exit signal for {symbol}: {reason}")
                    exit_info = await self.strategy.execute_exit(symbol)

                    if exit_info:
                        pnl = exit_info.get("pnl", {})
                        net_profit_inr = pnl.get("net_profit_inr", 0)
                        self._daily_profit += net_profit_inr

                        # Remove from state
                        bot_state.remove_active_trade(symbol)

                        # Add to completed trades
                        bot_state.add_completed_trade({
                            "coin": symbol,
                            "entry_time": exit_info["entry_info"]["entry_time"].isoformat(),
                            "exit_time": exit_info["exit_time"].isoformat(),
                            "net_profit": round(net_profit_inr, 2),
                            "direction": exit_info["entry_info"]["direction"],
                            "notional": exit_info["entry_info"]["notional_inr"],
                        })

                        # Notify
                        await self.notifier.send_trade_closed(
                            symbol=symbol,
                            net_profit_inr=net_profit_inr,
                            pnl_breakdown=pnl,
                        )
            except Exception as e:
                logger.error(f"Exit check error for {symbol}: {e}", exc_info=True)

    async def _broadcast_state(self):
        """Send current state to all WebSocket subscribers."""
        await bot_state.broadcast_ws("portfolio", bot_state.get_portfolio_dict())
        await bot_state.broadcast_ws("status", bot_state.get_status_dict())

        active = bot_state.get_active_trades_list()
        if active:
            await bot_state.broadcast_ws("running_trade", active[0] if active else {})

        trades = bot_state.get_last_trades(5)
        if trades:
            await bot_state.broadcast_ws("trades", {"trades": trades})

    async def _check_daily_reset(self):
        """Check if we need to reset daily profit tracker."""
        today = datetime.now(tz=timezone.utc).date()
        if today != self._last_daily_reset:
            # Send daily summary before resetting
            if self._daily_profit != 0:
                await self.notifier.send_daily_summary(
                    profit=self._daily_profit,
                    trade_count=len(bot_state.completed_trades),
                )
            self._daily_profit = 0.0
            self._last_daily_reset = today

    async def cleanup(self):
        """Clean up resources on shutdown."""
        await self.stop()
        await self.delta.close()
        await self.coinswitch.close()
        logger.info("Bot engine cleaned up")
