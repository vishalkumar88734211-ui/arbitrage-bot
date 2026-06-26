"""
CoinSwitch PRO Exchange API Client - SIMULATOR MODE.
This adapter simulates CoinSwitch PRO with realistic prices for testing.
Replace with real API client once credentials are verified.
"""
import logging
import random
from typing import Dict, List, Optional
from datetime import datetime, timezone

from app.config import settings
from app.exchanges.base import BaseExchange, Position, OrderResult

logger = logging.getLogger(__name__)


class CoinSwitchPro(BaseExchange):
    """
    Simulated CoinSwitch PRO API client for testing.
    Generates realistic prices based on Delta Exchange prices with small spread.
    """

    def __init__(self):
        self.base_url = "https://coinswitch.co"
        self.api_key = settings.COINSWITCH_API_KEY
        self._simulated_balance_usdt = 5.05  # ₹429.53 INR / 85 = ~$5.05 USDT
        self._open_positions: List[Position] = []
        self.exchange_id = "EXCHANGE_2"

    async def connect(self) -> bool:
        """Simulate successful connection."""
        logger.info("Connected to CoinSwitch PRO (SIMULATOR MODE)")
        return True

    async def get_balance(self) -> Dict[str, float]:
        """Return simulated balance."""
        return {
            "available": self._simulated_balance_usdt,
            "total": self._simulated_balance_usdt,
            "currency": "USDT",
        }

    async def get_price(self, symbol: str) -> float:
        """
        Get simulated price based on Delta Exchange price with small variance.
        In production, this would call the real CoinSwitch API.
        """
        try:
            # Import Delta to get real price, then add small spread
            from app.exchanges.delta_exchange import DeltaExchange
            delta = DeltaExchange()
            delta_price = await delta.get_price(symbol)
            
            if delta_price > 0:
                # Simulate CoinSwitch price with 0.01% - 0.05% variance
                variance = random.uniform(-0.0005, 0.0005)
                cs_price = delta_price * (1 + variance)
                logger.debug(f"Simulated {symbol} price: Delta=${delta_price:.2f}, CS=${cs_price:.2f}")
                return cs_price
            
            return 0.0
        except Exception as e:
            logger.error(f"Error getting simulated price for {symbol}: {e}")
            return 0.0

    async def get_all_prices(self) -> Dict[str, float]:
        """Get simulated prices for all symbols."""
        symbols = await self.get_supported_symbols()
        prices = {}
        for symbol in symbols:
            price = await self.get_price(symbol)
            if price > 0:
                prices[symbol] = price
        return prices

    async def get_funding_rate(self, symbol: str) -> float:
        """Return simulated funding rate (varies by symbol for arbitrage testing)."""
        # Simulate different funding rates per symbol to create arbitrage opportunities
        base_rates = {
            "BTCINR": 0.0001,    # 0.01%
            "ETHINR": 0.00012,   # 0.012%
            "SOLINR": 0.00015,   # 0.015%
            "BNBINR": 0.00008,   # 0.008%
        }
        base = base_rates.get(symbol, 0.0001)
        # Add random variance (±20%) to create spread opportunities
        return base * (1 + random.uniform(-0.2, 0.2))

    async def get_next_funding_time(self, symbol: str) -> Optional[datetime]:
        """Return next funding time (every 8 hours)."""
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        # Round up to next 8-hour interval (00:00, 08:00, 16:00 UTC)
        hours = now.hour
        next_funding_hour = ((hours // 8) + 1) * 8
        if next_funding_hour >= 24:
            next_funding_hour = 0
        next_funding = now.replace(hour=next_funding_hour, minute=0, second=0, microsecond=0)
        if next_funding <= now:
            next_funding += timedelta(days=1)
        return next_funding

    async def get_max_leverage(self, symbol: str) -> int:
        """Return max leverage for symbol."""
        return 20  # CoinSwitch typically offers up to 20x

    async def get_supported_symbols(self) -> List[str]:
        """Return supported symbols."""
        return ["BTC", "ETH", "SOL", "DOGE", "XRP", "ADA", "MATIC", "AVAX", "LINK", "DOT"]

    async def set_leverage(self, symbol: str, leverage: int) -> bool:
        """Simulate setting leverage."""
        logger.info(f"Set leverage {leverage}x for {symbol} on CoinSwitch (SIMULATOR)")
        return True

    async def place_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        leverage: int,
    ) -> OrderResult:
        """Simulate placing an order."""
        try:
            price = await self.get_price(symbol)
            logger.info(
                f"Simulated order: {side} {quantity} {symbol} @ ${price:.2f} ({leverage}x leverage)"
            )
            
            # Simulate successful order
            return OrderResult(
                success=True,
                order_id=f"SIM-{random.randint(100000, 999999)}",
                filled_quantity=quantity,
                filled_price=price,
            )
        except Exception as e:
            logger.error(f"Error in simulated order: {e}")
            return OrderResult(success=False, error=str(e))

    async def close_position(self, symbol: str) -> OrderResult:
        """Simulate closing a position."""
        try:
            # Find and remove position
            position = next((p for p in self._open_positions if p.symbol == symbol), None)
            if position:
                self._open_positions.remove(position)
                logger.info(f"Simulated close position: {symbol}")
                return OrderResult(success=True)
            
            return OrderResult(success=True, error="No position to close")
        except Exception as e:
            logger.error(f"Error closing simulated position: {e}")
            return OrderResult(success=False, error=str(e))

    async def get_open_positions(self) -> List[Position]:
        """Return open positions."""
        return self._open_positions

    async def close(self):
        """Cleanup (nothing to cleanup in simulator)."""
        pass
