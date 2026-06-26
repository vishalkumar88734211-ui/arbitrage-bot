"""
Funding Monitor - Tracks funding settlement times across exchanges.
Determines optimal entry and exit windows for arbitrage trades.
"""
import logging
from typing import Dict, Optional, Tuple
from datetime import datetime, timezone, timedelta

from app.exchanges.base import BaseExchange

logger = logging.getLogger(__name__)


class FundingMonitor:
    """
    Monitors funding settlement schedules and determines when to enter/exit positions.

    Funding windows:
    - Entry window: [T - entry_minutes, T - entry_minutes + 1min]
    - Exit window: [T + exit_minutes - 1min, T + exit_minutes]

    Where T is the funding settlement time.
    """

    def __init__(
        self,
        delta: BaseExchange,
        coinswitch: BaseExchange,
        entry_minutes: int = 5,
        exit_minutes: int = 5,
    ):
        self.delta = delta
        self.coinswitch = coinswitch
        self.entry_minutes = entry_minutes
        self.exit_minutes = exit_minutes
        self._last_funding_time: Dict[str, datetime] = {}

    async def get_next_funding_time(self, symbol: str) -> Optional[datetime]:
        """
        Get the earliest next funding time between both exchanges.
        Uses the sooner of the two to ensure positions are ready on both sides.
        """
        delta_time = await self.delta.get_next_funding_time(symbol)
        cs_time = await self.coinswitch.get_next_funding_time(symbol)

        if delta_time and cs_time:
            return min(delta_time, cs_time)
        return delta_time or cs_time

    async def get_all_funding_times(self, symbols: list) -> Dict[str, datetime]:
        """Get next funding times for multiple symbols."""
        funding_times = {}
        for symbol in symbols:
            ft = await self.get_next_funding_time(symbol)
            if ft:
                funding_times[symbol] = ft
        return funding_times

    async def is_entry_window(self, symbol: str) -> Tuple[bool, int]:
        """
        Check if we're in the entry window (T - entry_minutes before funding).

        Returns:
            (is_in_window, seconds_until_funding)
        """
        funding_time = await self.get_next_funding_time(symbol)
        if not funding_time:
            return False, -1

        now = datetime.now(tz=timezone.utc)
        seconds_until = (funding_time - now).total_seconds()

        # Entry window: between (entry_minutes + 1) and (entry_minutes - 0.5) before funding
        entry_start = self.entry_minutes * 60 + 30  # 5min 30sec before
        entry_end = self.entry_minutes * 60 - 60  # 4min before

        is_in_window = entry_end <= seconds_until <= entry_start
        return is_in_window, int(seconds_until)

    async def is_exit_window(self, symbol: str) -> Tuple[bool, int]:
        """
        Check if we're in the exit window (T + exit_minutes after funding).

        Returns:
            (is_in_window, seconds_since_funding)
        """
        funding_time = await self.get_next_funding_time(symbol)
        if not funding_time:
            return False, -1

        now = datetime.now(tz=timezone.utc)
        seconds_since = (now - funding_time).total_seconds()

        # Exit window: between 0 and exit_minutes after funding
        exit_start = 0
        exit_end = self.exit_minutes * 60

        is_in_window = exit_start <= seconds_since <= exit_end
        return is_in_window, int(seconds_since)

    async def get_time_to_funding(self, symbol: str) -> int:
        """Get seconds until next funding settlement. Negative if past due."""
        funding_time = await self.get_next_funding_time(symbol)
        if not funding_time:
            return -1
        now = datetime.now(tz=timezone.utc)
        return int((funding_time - now).total_seconds())

    async def get_time_since_funding(self, symbol: str) -> int:
        """Get seconds since last funding settlement."""
        funding_time = await self.get_next_funding_time(symbol)
        if not funding_time:
            return -1
        now = datetime.now(tz=timezone.utc)
        return int((now - funding_time).total_seconds())

    async def has_sufficient_entry_time(self, symbol: str) -> bool:
        """
        Check if there's enough time to execute orders before funding.
        Requires at least 2 minutes to safely place orders.
        """
        seconds = await self.get_time_to_funding(symbol)
        return seconds >= 120  # At least 2 minutes

    async def should_enter(self, symbol: str) -> Tuple[bool, str]:
        """
        Master check: should we enter a position for this symbol now?

        Returns:
            (should_enter, reason)
        """
        in_window, seconds = await self.is_entry_window(symbol)

        if not in_window:
            if seconds > self.entry_minutes * 60:
                return False, f"Too early: {seconds}s until funding"
            return False, f"Entry window passed for {symbol}"

        if not await self.has_sufficient_entry_time(symbol):
            return False, f"Insufficient time to execute orders safely"

        return True, "Entry window active"

    async def should_exit(self, symbol: str) -> Tuple[bool, str]:
        """
        Master check: should we exit the position for this symbol now?

        Returns:
            (should_exit, reason)
        """
        in_window, seconds = await self.is_exit_window(symbol)

        if in_window:
            return True, f"Exit window active: {seconds}s since funding"

        return False, "Not in exit window"
