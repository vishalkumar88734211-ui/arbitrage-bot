"""
SQLAlchemy ORM models for persisting trade and funding data.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum
from sqlalchemy.sql import func
from app.database import Base
import enum


class TradeStatus(str, enum.Enum):
    """Status lifecycle for a trade."""
    OPEN = "open"
    CLOSED = "closed"
    PARTIAL = "partial"
    CANCELLED = "cancelled"
    FAILED = "failed"


class Trade(Base):
    """
    Represents a completed or in-progress arbitrage trade.
    Stores entry/exit prices on both exchanges, funding received, fees, and net profit.
    """
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    coin = Column(String(50), nullable=False, index=True)

    # Timestamps
    entry_time = Column(DateTime(timezone=True), server_default=func.now())
    exit_time = Column(DateTime(timezone=True), nullable=True)

    # Entry prices
    delta_entry_price = Column(Float, nullable=False)
    coinswitch_entry_price = Column(Float, nullable=False)

    # Exit prices
    delta_exit_price = Column(Float, nullable=True)
    coinswitch_exit_price = Column(Float, nullable=True)

    # Position details
    quantity = Column(Float, nullable=False)
    leverage = Column(Integer, nullable=False)
    notional_value = Column(Float, nullable=False)

    # Direction: "long_delta_short_cs" or "short_delta_long_cs"
    direction = Column(String(30), nullable=False)

    # P&L breakdown
    funding_received = Column(Float, default=0.0)
    fees_paid = Column(Float, default=0.0)
    net_profit = Column(Float, default=0.0)

    # Status
    status = Column(SAEnum(TradeStatus), default=TradeStatus.OPEN, nullable=False)

    def __repr__(self):
        return f"<Trade {self.coin} {self.status} pnl={self.net_profit}>"


class DailySummary(Base):
    """Aggregated daily profit/loss summary."""
    __tablename__ = "daily_summaries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String(10), unique=True, nullable=False)
    total_trades = Column(Integer, default=0)
    winning_trades = Column(Integer, default=0)
    losing_trades = Column(Integer, default=0)
    total_profit = Column(Float, default=0.0)
    total_fees = Column(Float, default=0.0)
    total_funding = Column(Float, default=0.0)
