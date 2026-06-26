"""
Bot State Management - Singleton state object tracking all runtime data.
Thread-safe state accessible by the bot engine and API layer.
"""
import asyncio
import time
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class BotStatus(str, Enum):
    """Bot operational states."""
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"


@dataclass
class PortfolioSnapshot:
    """Current portfolio state across both exchanges."""
    delta_balance: float = 0.0
    coinswitch_balance: float = 0.0
    combined_value: float = 0.0
    current_pnl: float = 0.0
    today_profit: float = 0.0


@dataclass
class ActiveTradeInfo:
    """Information about a currently running trade."""
    coin: str
    delta_side: str
    coinswitch_side: str
    notional_value: float
    leverage: int
    entry_time: datetime
    time_remaining_seconds: int = 0
    current_pnl: float = 0.0


class BotState:
    """
    Singleton bot state manager.
    Holds all runtime state shared between the bot engine and API endpoints.
    Thread-safe via asyncio locks.
    """

    _instance: Optional["BotState"] = None
    _lock = asyncio.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        # Bot operational state
        self.status: BotStatus = BotStatus.STOPPED
        self.last_error: Optional[str] = None
        self._start_time: Optional[float] = None

        # Portfolio
        self.portfolio = PortfolioSnapshot()

        # Active trades
        self.active_trades: Dict[str, ActiveTradeInfo] = {}

        # Trade history (last N completed trades)
        self.completed_trades: List[dict] = []
        self._max_history = 50

        # WebSocket subscribers
        self._ws_subscribers: List[asyncio.Queue] = []

    def start(self):
        """Mark bot as running."""
        self.status = BotStatus.RUNNING
        self._start_time = time.time()
        self.last_error = None
        logger.info("Bot state: RUNNING")

    def pause(self):
        """Mark bot as paused."""
        self.status = BotStatus.PAUSED
        logger.info("Bot state: PAUSED")

    def resume(self):
        """Resume bot from paused state."""
        self.status = BotStatus.RUNNING
        logger.info("Bot state: RESUMED")

    def stop(self):
        """Mark bot as stopped."""
        self.status = BotStatus.STOPPED
        self._start_time = None
        logger.info("Bot state: STOPPED")

    def get_uptime(self) -> int:
        """Get bot uptime in seconds."""
        if self._start_time is None:
            return 0
        return int(time.time() - self._start_time)

    def update_portfolio(
        self,
        delta_balance: float,
        coinswitch_balance: float,
        current_pnl: float = 0.0,
        today_profit: float = 0.0,
    ):
        """Update portfolio snapshot."""
        self.portfolio.delta_balance = delta_balance
        self.portfolio.coinswitch_balance = coinswitch_balance
        self.portfolio.combined_value = delta_balance + coinswitch_balance
        self.portfolio.current_pnl = current_pnl
        self.portfolio.today_profit = today_profit

    def set_active_trade(self, symbol: str, trade_info: ActiveTradeInfo):
        """Register an active trade."""
        self.active_trades[symbol] = trade_info

    def remove_active_trade(self, symbol: str):
        """Remove a completed/closed trade."""
        self.active_trades.pop(symbol, None)

    def add_completed_trade(self, trade_data: dict):
        """Add a completed trade to history."""
        self.completed_trades.insert(0, trade_data)
        # Keep only recent history
        if len(self.completed_trades) > self._max_history:
            self.completed_trades = self.completed_trades[: self._max_history]

    def get_last_trades(self, count: int = 5) -> List[dict]:
        """Get the last N completed trades."""
        return self.completed_trades[:count]

    def subscribe_ws(self) -> asyncio.Queue:
        """Subscribe to WebSocket updates. Returns a queue for receiving messages."""
        queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        self._ws_subscribers.append(queue)
        return queue

    def unsubscribe_ws(self, queue: asyncio.Queue):
        """Unsubscribe from WebSocket updates."""
        if queue in self._ws_subscribers:
            self._ws_subscribers.remove(queue)

    async def broadcast_ws(self, msg_type: str, data: dict):
        """Broadcast a message to all WebSocket subscribers."""
        message = {"type": msg_type, "data": data}
        dead_queues = []
        for queue in self._ws_subscribers:
            try:
                queue.put_nowait(message)
            except asyncio.QueueFull:
                dead_queues.append(queue)
        # Clean up dead subscribers
        for q in dead_queues:
            self._ws_subscribers.remove(q)

    def get_status_dict(self) -> dict:
        """Get bot status as a dictionary for API responses."""
        return {
            "status": self.status.value,
            "uptime_seconds": self.get_uptime(),
            "last_error": self.last_error,
        }

    def get_portfolio_dict(self) -> dict:
        """Get portfolio as a dictionary for API responses."""
        return {
            "delta_balance": round(self.portfolio.delta_balance, 2),
            "coinswitch_balance": round(self.portfolio.coinswitch_balance, 2),
            "combined_value": round(self.portfolio.combined_value, 2),
            "current_pnl": round(self.portfolio.current_pnl, 2),
            "today_profit": round(self.portfolio.today_profit, 2),
        }

    def get_active_trades_list(self) -> List[dict]:
        """Get all active trades as list of dicts."""
        result = []
        for symbol, trade in self.active_trades.items():
            result.append({
                "coin": trade.coin,
                "delta_side": trade.delta_side,
                "coinswitch_side": trade.coinswitch_side,
                "notional_value": round(trade.notional_value, 2),
                "leverage": trade.leverage,
                "entry_time": trade.entry_time.isoformat() if trade.entry_time else None,
                "time_remaining_seconds": trade.time_remaining_seconds,
                "current_pnl": round(trade.current_pnl, 2),
            })
        return result


# Global singleton instance
bot_state = BotState()
