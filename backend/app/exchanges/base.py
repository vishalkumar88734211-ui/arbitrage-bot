"""
Abstract base class defining the exchange interface.
All exchange adapters must implement these methods.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass


@dataclass
class Position:
    """Represents an open position on an exchange."""
    symbol: str
    side: str  # "long" or "short"
    quantity: float
    entry_price: float
    current_price: float
    unrealized_pnl: float
    leverage: int


@dataclass
class OrderResult:
    """Result of an order placement."""
    success: bool
    order_id: Optional[str] = None
    filled_quantity: float = 0.0
    filled_price: float = 0.0
    error: Optional[str] = None


class BaseExchange(ABC):
    """
    Abstract exchange interface.
    All exchange adapters (Delta, CoinSwitch, etc.) must implement these methods.
    """

    @abstractmethod
    async def connect(self) -> bool:
        """Verify API connection and authentication."""
        pass

    @abstractmethod
    async def get_balance(self) -> Dict[str, float]:
        """
        Get account balances.
        Returns: {"available": float, "total": float, "currency": str}
        """
        pass

    @abstractmethod
    async def get_price(self, symbol: str) -> float:
        """Get current market price for a symbol."""
        pass

    @abstractmethod
    async def get_all_prices(self) -> Dict[str, float]:
        """Get prices for all perpetual pairs."""
        pass

    @abstractmethod
    async def get_funding_rate(self, symbol: str) -> float:
        """Get current funding rate for a symbol."""
        pass

    @abstractmethod
    async def get_next_funding_time(self, symbol: str) -> Optional[datetime]:
        """Get next funding settlement timestamp."""
        pass

    @abstractmethod
    async def get_max_leverage(self, symbol: str) -> int:
        """Get maximum available leverage for a symbol."""
        pass

    @abstractmethod
    async def get_supported_symbols(self) -> List[str]:
        """Get list of supported perpetual futures symbols."""
        pass

    @abstractmethod
    async def place_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        leverage: int,
    ) -> OrderResult:
        """
        Place a market order.
        Args:
            symbol: Trading pair (e.g., "BTCUSDT")
            side: "buy" or "sell"
            quantity: Order quantity in base currency
            leverage: Leverage to use
        Returns: OrderResult with fill details
        """
        pass

    @abstractmethod
    async def close_position(self, symbol: str) -> OrderResult:
        """Close an existing position for a symbol."""
        pass

    @abstractmethod
    async def get_open_positions(self) -> List[Position]:
        """Get all currently open positions."""
        pass

    @abstractmethod
    async def set_leverage(self, symbol: str, leverage: int) -> bool:
        """Set leverage for a trading pair. Returns True on success."""
        pass
