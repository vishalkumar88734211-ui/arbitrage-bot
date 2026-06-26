"""
Pydantic schemas for API request/response serialization.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PortfolioResponse(BaseModel):
    """Current portfolio snapshot."""
    delta_balance: float
    coinswitch_balance: float
    combined_value: float
    current_pnl: float
    today_profit: float


class TradeResponse(BaseModel):
    """Single trade record for API responses."""
    id: int
    coin: str
    entry_time: Optional[datetime] = None
    exit_time: Optional[datetime] = None
    delta_entry_price: float
    coinswitch_entry_price: float
    delta_exit_price: Optional[float] = None
    coinswitch_exit_price: Optional[float] = None
    quantity: float
    leverage: int
    notional_value: float
    direction: str
    funding_received: float
    fees_paid: float
    net_profit: float
    status: str

    class Config:
        from_attributes = True


class RunningTradeResponse(BaseModel):
    """Currently active trade information."""
    coin: str
    delta_side: str  # "long" or "short"
    coinswitch_side: str  # "long" or "short"
    notional_value: float
    leverage: int
    time_remaining_seconds: int
    current_pnl: float
    entry_time: Optional[datetime] = None


class BotStatusResponse(BaseModel):
    """Current bot state."""
    status: str  # "stopped", "running", "paused"
    last_error: Optional[str] = None
    uptime_seconds: int = 0


class BotActionResponse(BaseModel):
    """Response for bot control actions."""
    success: bool
    message: str
    new_status: str


class WebSocketMessage(BaseModel):
    """Message sent over WebSocket to dashboard."""
    type: str  # "portfolio", "trade", "running_trade", "status", "error"
    data: dict
