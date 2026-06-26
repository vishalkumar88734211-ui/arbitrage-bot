"""
Core Arbitrage Strategy - Orchestrates trade execution between exchanges.
Coordinates entry/exit logic, notional matching, and simultaneous order placement.

Delta India Integration:
- Delta prices are in USD, CoinSwitch PRO prices are in INR
- 1 USD = 85.0 INR (fixed multiplier for Delta India)
- All spread calculations normalize to INR before comparison
- Target notional: ₹2000 INR (₹400 capital × 5x leverage)
"""
import asyncio
import logging
from typing import Optional, Dict
from datetime import datetime, timezone

from app.exchanges.base import BaseExchange, OrderResult
from app.strategy.funding_monitor import FundingMonitor
from app.database import AsyncSessionLocal
from app.models import Trade, TradeStatus
from app.config import settings

logger = logging.getLogger(__name__)

# Platform constant: Delta India fixed multiplier
DELTA_INR_RATE = settings.DELTA_INR_RATE  # 1 USD = 85.0 INR
TARGET_NOTIONAL_INR = settings.TARGET_NOTIONAL_INR  # ₹2000 INR
FUNDING_RATE_SPREAD_THRESHOLD = settings.FUNDING_RATE_SPREAD_THRESHOLD  # 0.30%
ESTIMATED_FEE_PERCENT = 0.05  # 0.05% trading fee per side (estimate)


class ArbitrageStrategy:
    """
    Core arbitrage strategy engine with Delta India INR normalization.

    Workflow:
    1. Scan common symbols on both exchanges
    2. Normalize Delta USD prices to INR using 85.0 multiplier
    3. Calculate INR spread between normalized Delta and CoinSwitch PRO
    4. Validate trade via risk manager
    5. Execute simultaneous orders on both exchanges
    6. Monitor and close positions at exit window
    """

    def __init__(
        self,
        delta: BaseExchange,
        coinswitch: BaseExchange,
        funding_monitor: FundingMonitor,
        risk_manager: "RiskManager",
    ):
        self.delta = delta
        self.coinswitch = coinswitch
        self.funding_monitor = funding_monitor
        self.risk_manager = risk_manager
        self._active_trades: Dict[str, dict] = {}
        self._common_symbols_cache: Optional[list] = None
        self._symbols_cache_time: float = 0
        self._symbols_cache_ttl: float = 300

    @staticmethod
    def normalize_delta_usd_to_inr(usd_price: float) -> float:
        """
        Convert Delta Exchange USD price to INR using the fixed 85.0 multiplier.
        
        Args:
            usd_price: Price from Delta Exchange in USD
            
        Returns:
            Normalized price in INR
        """
        return usd_price * DELTA_INR_RATE

    @staticmethod
    def calculate_spread_inr(delta_usd_price: float, cs_inr_price: float) -> tuple:
        """
        Calculate the INR-normalized spread between Delta and CoinSwitch PRO.
        
        Args:
            delta_usd_price: Delta price in USD
            cs_inr_price: CoinSwitch price in INR
            
        Returns:
            (spread_percent, direction, delta_inr_normalized)
            - direction: "long_delta_short_cs" if Delta cheaper
            - direction: "short_delta_long_cs" if Delta expensive
        """
        delta_inr = ArbitrageStrategy.normalize_delta_usd_to_inr(delta_usd_price)
        
        if delta_inr <= 0 or cs_inr_price <= 0:
            return 0.0, "none", 0.0
        
        spread_percent = abs(delta_inr - cs_inr_price) / min(delta_inr, cs_inr_price) * 100
        
        if delta_inr < cs_inr_price:
            direction = "long_delta_short_cs"  # Buy cheap Delta, sell expensive CS
        else:
            direction = "short_delta_long_cs"  # Sell expensive Delta, buy cheap CS
        
        return spread_percent, direction, delta_inr

    @staticmethod
    def calculate_funding_rate_spread(
        delta_funding_rate: float,
        cs_funding_rate: float,
        notional_inr: float,
        fee_percent: float = ESTIMATED_FEE_PERCENT,
    ) -> tuple:
        """
        Calculate funding rate spread and determine trade direction.
        
        Args:
            delta_funding_rate: Delta funding rate (decimal, e.g., 0.0001 = 0.01%)
            cs_funding_rate: CoinSwitch funding rate (decimal)
            notional_inr: Trade notional value in INR
            fee_percent: Estimated trading fee percent per side
            
        Returns:
            (funding_spread_percent, direction, net_funding_profit_inr)
            - direction: "long_delta_short_cs" or "short_delta_long_cs"
            - net_funding_profit_inr: Expected profit after fees (must be > 0)
        """
        # Calculate funding spread (absolute difference)
        funding_spread = abs(delta_funding_rate - cs_funding_rate)
        funding_spread_percent = funding_spread * 100  # Convert to percentage
        
        # Determine direction based on which exchange pays more
        # LONG receives funding when rate is POSITIVE
        # SHORT pays funding when rate is POSITIVE
        # We want to LONG the higher rate and SHORT the lower rate
        
        if delta_funding_rate > cs_funding_rate:
            # Delta pays more → LONG Delta, SHORT CoinSwitch
            direction = "long_delta_short_cs"
            # Net funding = (receive from Delta LONG) - (pay to CoinSwitch SHORT)
            gross_funding = (delta_funding_rate - cs_funding_rate) * notional_inr
        else:
            # CoinSwitch pays more → SHORT Delta, LONG CoinSwitch
            direction = "short_delta_long_cs"
            # Net funding = (receive from CoinSwitch LONG) - (pay to Delta SHORT)
            gross_funding = (cs_funding_rate - delta_funding_rate) * notional_inr
        
        # Calculate trading fees (both sides)
        # Fee = notional × fee% × 2 (entry + exit)
        trading_fees = notional_inr * (fee_percent / 100) * 2
        
        # Net profit after fees
        net_funding_profit_inr = gross_funding - trading_fees
        
        return funding_spread_percent, direction, net_funding_profit_inr

    @staticmethod
    def calculate_quantity_for_notional_inr(notional_inr: float, price_inr: float) -> float:
        """
        Calculate quantity based on target INR notional and INR price.
        
        Quantity = Target Notional (INR) / Current Price (INR)
        
        Args:
            notional_inr: Target notional value in INR (₹2000)
            price_inr: Current price in INR
            
        Returns:
            Quantity to trade
        """
        if price_inr <= 0:
            return 0.0
        return notional_inr / price_inr

    async def get_common_symbols(self) -> list:
        """Find symbols available on both exchanges. Caches result for 5 min."""
        import time
        now = time.time()
        if self._common_symbols_cache is not None and (now - self._symbols_cache_time) < self._symbols_cache_ttl:
            return self._common_symbols_cache
        delta_symbols = set(await self.delta.get_supported_symbols())
        cs_symbols = set(await self.coinswitch.get_supported_symbols())
        common = list(delta_symbols & cs_symbols)
        logger.info(f"Common symbols: {len(common)} - {common[:5]}...")
        self._common_symbols_cache = common
        self._symbols_cache_time = now
        return common

    async def scan_opportunities(self) -> list:
        """
        Scan all common symbols for FUNDING RATE arbitrage opportunities.
        Uses funding rate spread (≥0.30%) instead of price spread.
        Ensures net funding receipt is positive after fees.
        
        Returns list of (symbol, funding_spread_percent, direction, trade_params) tuples.
        """
        symbols = await self.get_common_symbols()
        opportunities = []

        for symbol in symbols:
            try:
                # Get funding rates from both exchanges
                delta_funding_rate = await self.delta.get_funding_rate(symbol)
                cs_funding_rate = await self.coinswitch.get_funding_rate(symbol)

                if delta_funding_rate is None or cs_funding_rate is None:
                    continue

                # Calculate funding rate spread and determine direction
                funding_spread, direction, net_profit = self.calculate_funding_rate_spread(
                    delta_funding_rate,
                    cs_funding_rate,
                    TARGET_NOTIONAL_INR,
                )

                # Check if funding spread meets threshold
                if funding_spread < FUNDING_RATE_SPREAD_THRESHOLD:
                    continue

                # CRITICAL: Only trade if net funding profit is POSITIVE after fees
                if net_profit <= 0:
                    continue

                # Check if we're in funding entry window
                should_enter, entry_reason = await self.funding_monitor.should_enter(symbol)
                if not should_enter:
                    continue

                # Get current prices for quantity calculation
                try:
                    delta_usd_price = await self.delta.get_price(symbol)
                    cs_inr_price = await self.coinswitch.get_price(symbol)
                    
                    # Normalize Delta price to INR
                    delta_inr_price = self.normalize_delta_usd_to_inr(delta_usd_price)
                except Exception as e:
                    logger.error(f"Error fetching prices for {symbol}: {e}")
                    continue

                if delta_usd_price <= 0 or cs_inr_price <= 0:
                    continue

                # Build trade parameters
                params = {
                    "direction": direction,
                    "funding_spread_percent": funding_spread,
                    "delta_funding_rate": delta_funding_rate,
                    "cs_funding_rate": cs_funding_rate,
                    "delta_usd_price": delta_usd_price,
                    "delta_inr_price": delta_inr_price,
                    "cs_inr_price": cs_inr_price,
                    "notional_inr": TARGET_NOTIONAL_INR,
                    "net_funding_profit_inr": net_profit,
                }

                opportunities.append((symbol, funding_spread, direction, params))
                logger.info(
                    f"Funding arb: {symbol} | Delta FR={delta_funding_rate*100:.4f}% | "
                    f"CS FR={cs_funding_rate*100:.4f}% | Spread={funding_spread:.2f}% | "
                    f"Net Profit=₹{net_profit:.2f} | {direction}"
                )

            except Exception as e:
                logger.error(f"Error scanning {symbol}: {e}")

        # Sort by net profit (highest first)
        opportunities.sort(key=lambda x: x[3].get("net_funding_profit_inr", 0), reverse=True)
        return opportunities

    async def execute_entry(self, symbol: str, params: dict) -> Optional[dict]:
        """
        Execute simultaneous entry orders on both exchanges with INR notional.
        
        Args:
            symbol: Trading pair
            params: Trade parameters with INR notional
            
        Returns:
            Trade info dict or None on failure
        """
        direction = params["direction"]
        leverage = 5  # CoinSwitch PRO max leverage (5x)
        notional_inr = TARGET_NOTIONAL_INR
        
        # Calculate quantities using INR notional and INR prices
        qty_delta = self.calculate_quantity_for_notional_inr(notional_inr, params["delta_inr_price"])
        qty_cs = self.calculate_quantity_for_notional_inr(notional_inr, params["cs_inr_price"])

        # Determine sides
        if direction == "long_delta_short_cs":
            delta_side = "buy"
            cs_side = "sell"
        else:
            delta_side = "sell"
            cs_side = "buy"

        logger.info(
            f"Executing entry: {symbol} | Delta {delta_side} {qty_delta:.6f} (@${params['delta_usd_price']:.2f}) | "
            f"CS {cs_side} {qty_cs:.6f} (@₹{params['cs_inr_price']:.2f}) | "
            f"Leverage {leverage}x | Notional ₹{notional_inr:.2f}"
        )

        # Execute simultaneously using asyncio.gather
        delta_result, cs_result = await asyncio.gather(
            self.delta.place_order(symbol, delta_side, qty_delta, leverage),
            self.coinswitch.place_order(symbol, cs_side, qty_cs, leverage),
            return_exceptions=True,
        )

        # Handle exceptions from gather
        if isinstance(delta_result, Exception):
            logger.error(f"Delta order failed for {symbol}: {delta_result}")
            delta_result = OrderResult(success=False, error=str(delta_result))
        if isinstance(cs_result, Exception):
            logger.error(f"CoinSwitch order failed for {symbol}: {cs_result}")
            cs_result = OrderResult(success=False, error=str(cs_result))

        # Check results and handle partial fills
        if not delta_result.success and not cs_result.success:
            logger.error(f"Both orders failed for {symbol}")
            return None

        if not delta_result.success:
            logger.error(f"Delta failed, closing CS: {delta_result.error}")
            await self.coinswitch.close_position(symbol)
            return None

        if not cs_result.success:
            logger.error(f"CoinSwitch failed, closing Delta: {cs_result.error}")
            await self.delta.close_position(symbol)
            return None

        # Check for partial fills
        delta_partial = await self.risk_manager.handle_partial_fill(
            self.delta, symbol, delta_result.filled_quantity, qty_delta
        )
        cs_partial = await self.risk_manager.handle_partial_fill(
            self.coinswitch, symbol, cs_result.filled_quantity, qty_cs
        )

        if not delta_partial[0] or not cs_partial[0]:
            logger.warning(f"Partial fill handling failed for {symbol}")
            await asyncio.gather(
                self.delta.close_position(symbol),
                self.coinswitch.close_position(symbol),
            )
            return None

        # Record trade in database
        trade_info = {
            "symbol": symbol,
            "direction": direction,
            "delta_entry_price_usd": delta_result.filled_price,
            "cs_entry_price_inr": cs_result.filled_price,
            "delta_side": "long" if delta_side == "buy" else "short",
            "cs_side": "short" if cs_side == "sell" else "long",
            "quantity_delta": delta_result.filled_quantity,
            "quantity_cs": cs_result.filled_quantity,
            "leverage": leverage,
            "notional_inr": notional_inr,
            "delta_funding_rate": params.get("delta_funding_rate", 0),
            "cs_funding_rate": params.get("cs_funding_rate", 0),
            "entry_time": datetime.now(tz=timezone.utc),
        }

        await self._save_trade_entry(trade_info)

        self._active_trades[symbol] = trade_info
        logger.info(f"Entry successful: {symbol} notional=₹{notional_inr:.2f}")
        return trade_info

    async def execute_exit(self, symbol: str) -> Optional[dict]:
        """Execute simultaneous exit orders (close positions) on both exchanges."""
        if symbol not in self._active_trades:
            logger.warning(f"No active trade to exit for {symbol}")
            return None

        trade_info = self._active_trades[symbol]
        logger.info(f"Executing exit: {symbol}")

        delta_result, cs_result = await asyncio.gather(
            self.delta.close_position(symbol),
            self.coinswitch.close_position(symbol),
            return_exceptions=True,
        )

        if isinstance(delta_result, Exception):
            delta_result = OrderResult(success=False, error=str(delta_result))
        if isinstance(cs_result, Exception):
            cs_result = OrderResult(success=False, error=str(cs_result))

        exit_info = {
            "symbol": symbol,
            "delta_exit_price_usd": delta_result.filled_price if delta_result.success else 0,
            "cs_exit_price_inr": cs_result.filled_price if cs_result.success else 0,
            "exit_time": datetime.now(tz=timezone.utc),
            "delta_success": delta_result.success,
            "cs_success": cs_result.success,
        }

        pnl = self._calculate_pnl_inr(trade_info, exit_info)
        exit_info["pnl"] = pnl
        exit_info["entry_info"] = trade_info

        await self._update_trade_exit(symbol, exit_info, pnl)

        del self._active_trades[symbol]

        if delta_result.success and cs_result.success:
            logger.info(f"Exit successful: {symbol} PnL=₹{pnl['net_profit']:.2f}")
        else:
            logger.error(
                f"Exit partial failure: {symbol} "
                f"Delta={delta_result.success} CS={cs_result.success}"
            )

        return exit_info

    def _calculate_pnl_inr(self, entry: dict, exit_info: dict) -> dict:
        """
        Calculate profit/loss in INR for a completed arbitrage trade.
        
        Both legs are converted to INR for accurate P&L calculation.
        """
        direction = entry["direction"]
        delta_entry_usd = entry["delta_entry_price_usd"]
        cs_entry_inr = entry["cs_entry_price_inr"]
        delta_exit_usd = exit_info.get("delta_exit_price_usd", delta_entry_usd)
        cs_exit_inr = exit_info.get("cs_exit_price_inr", cs_entry_inr)
        qty_delta = entry.get("quantity_delta", 0)
        qty_cs = entry.get("quantity_cs", 0)

        # Convert Delta prices to INR
        delta_entry_inr = self.normalize_delta_usd_to_inr(delta_entry_usd)
        delta_exit_inr = self.normalize_delta_usd_to_inr(delta_exit_usd)

        if direction == "long_delta_short_cs":
            # Bought Delta (expecting rise), Sold CS (expecting fall)
            delta_pnl_inr = (delta_exit_inr - delta_entry_inr) * qty_delta
            cs_pnl_inr = (cs_entry_inr - cs_exit_inr) * qty_cs
        else:
            # Sold Delta (expecting fall), Bought CS (expecting rise)
            delta_pnl_inr = (delta_entry_inr - delta_exit_inr) * qty_delta
            cs_pnl_inr = (cs_exit_inr - cs_entry_inr) * qty_cs

        gross_pnl_inr = delta_pnl_inr + cs_pnl_inr

        # Calculate trading fees (0.05% per order × 4 orders)
        notional = entry.get("notional_inr", TARGET_NOTIONAL_INR)
        fees_inr = notional * 0.0005 * 4  # 0.05% × 4 = 0.20% total

        # Calculate funding income using ACTUAL funding rates from trade params
        delta_funding_rate = entry.get("delta_funding_rate", 0.0001)
        cs_funding_rate = entry.get("cs_funding_rate", 0.0001)
        
        # Funding calculation based on direction
        if direction == "long_delta_short_cs":
            # LONG Delta receives funding, SHORT CS pays funding
            funding_inr = (delta_funding_rate - cs_funding_rate) * notional
        else:
            # SHORT Delta pays funding, LONG CS receives funding
            funding_inr = (cs_funding_rate - delta_funding_rate) * notional
        
        # Net profit = price P&L + funding income - trading fees
        net_profit_inr = gross_pnl_inr + funding_inr - fees_inr

        return {
            "delta_pnl_inr": delta_pnl_inr,
            "cs_pnl_inr": cs_pnl_inr,
            "gross_pnl_inr": gross_pnl_inr,
            "funding_received_inr": funding_inr,
            "fees_paid_inr": fees_inr,
            "net_profit_inr": net_profit_inr,
        }

    async def _save_trade_entry(self, trade_info: dict):
        """Save a new trade entry to the database."""
        try:
            async with AsyncSessionLocal() as session:
                trade = Trade(
                    coin=trade_info["symbol"],
                    entry_time=trade_info["entry_time"],
                    delta_entry_price=trade_info["delta_entry_price_usd"],
                    coinswitch_entry_price=trade_info["cs_entry_price_inr"],
                    quantity=trade_info.get("quantity_delta", 0),
                    leverage=trade_info["leverage"],
                    notional_value=trade_info["notional_inr"],
                    direction=trade_info["direction"],
                    status=TradeStatus.OPEN,
                )
                session.add(trade)
                await session.commit()
        except Exception as e:
            logger.error(f"Error saving trade entry: {e}")

    async def _update_trade_exit(self, symbol: str, exit_info: dict, pnl: dict):
        """Update trade record with exit data and P&L in INR."""
        try:
            async with AsyncSessionLocal() as session:
                from sqlalchemy import select
                stmt = (
                    select(Trade)
                    .where(Trade.coin == symbol, Trade.status == TradeStatus.OPEN)
                    .order_by(Trade.entry_time.desc())
                    .limit(1)
                )
                result = await session.execute(stmt)
                trade = result.scalar_one_or_none()

                if trade:
                    trade.exit_time = exit_info["exit_time"]
                    trade.delta_exit_price = exit_info["delta_exit_price_usd"]
                    trade.coinswitch_exit_price = exit_info["cs_exit_price_inr"]
                    trade.funding_received = pnl["funding_received_inr"]
                    trade.fees_paid = pnl["fees_paid_inr"]
                    trade.net_profit = pnl["net_profit_inr"]
                    trade.status = TradeStatus.CLOSED
                    await session.commit()
                    logger.info(f"Trade {trade.id} closed: {symbol} PnL=₹{pnl['net_profit_inr']:.2f}")
        except Exception as e:
            logger.error(f"Error updating trade exit: {e}")

    def get_active_trades(self) -> Dict[str, dict]:
        """Return currently active trades."""
        return self._active_trades.copy()

    def has_active_trade(self, symbol: str) -> bool:
        """Check if there's an active trade for a symbol."""
        return symbol in self._active_trades
"""
Core Arbitrage Strategy - Orchestrates trade execution between exchanges.
Coordinates entry/exit logic, notional matching, and simultaneous order placement.
"""
import asyncio
import logging
from typing import Optional, Dict
from datetime import datetime, timezone

from app.exchanges.base import BaseExchange, OrderResult
from app.strategy.risk_manager import RiskManager
from app.strategy.funding_monitor import FundingMonitor
from app.database import AsyncSessionLocal
from app.models import Trade, TradeStatus

logger = logging.getLogger(__name__)


class ArbitrageStrategy:
    """
    Core arbitrage strategy engine.

    Workflow:
    1. Scan common symbols on both exchanges
    2. Compare prices, check funding windows
    3. Validate trade via risk manager
    4. Execute simultaneous orders on both exchanges
    5. Monitor and close positions at exit window
    """

    def __init__(
        self,
        delta: BaseExchange,
        coinswitch: BaseExchange,
        funding_monitor: FundingMonitor,
        risk_manager: RiskManager,
    ):
        self.delta = delta
        self.coinswitch = coinswitch
        self.funding_monitor = funding_monitor
        self.risk_manager = risk_manager
        self._active_trades: Dict[str, dict] = {}  # symbol -> trade info
        self._common_symbols_cache: Optional[list] = None
        self._symbols_cache_time: float = 0
        self._symbols_cache_ttl: float = 300  # Refresh every 5 minutes

    async def get_common_symbols(self) -> list:
        """Find symbols available on both exchanges. Caches result for 5 min."""
        import time
        now = time.time()
        if self._common_symbols_cache is not None and (now - self._symbols_cache_time) < self._symbols_cache_ttl:
            return self._common_symbols_cache
        delta_symbols = set(await self.delta.get_supported_symbols())
        cs_symbols = set(await self.coinswitch.get_supported_symbols())
        common = list(delta_symbols & cs_symbols)
        logger.info(f"Common symbols: {len(common)} - {common[:5]}...")
        self._common_symbols_cache = common
        self._symbols_cache_time = now
        return common

    async def scan_opportunities(self) -> list:
        """
        Scan all common symbols for arbitrage opportunities.
        Uses batch price fetching for performance.
        Returns list of (symbol, diff_percent, direction, trade_params) tuples.
        """
        symbols = await self.get_common_symbols()
        opportunities = []

        # Batch-fetch all prices from both exchanges
        try:
            cs_prices = await self.coinswitch.get_all_prices()
        except Exception as e:
            logger.error(f"Error fetching CoinSwitch prices: {e}")
            cs_prices = {}

        for symbol in symbols:
            try:
                # Only fetch Delta price individually (CoinSwitch batched above)
                delta_price = await self.delta.get_price(symbol)
                cs_price = cs_prices.get(symbol, 0)

                if delta_price <= 0 or cs_price <= 0:
                    continue

                is_valid, reason, params = await self.risk_manager.validate_trade(
                    symbol, delta_price, cs_price
                )

                if is_valid:
                    # Also check funding window
                    should_enter, entry_reason = await self.funding_monitor.should_enter(symbol)
                    if should_enter:
                        params["delta_price"] = delta_price
                        params["cs_price"] = cs_price
                        opportunities.append((symbol, params["diff_percent"], params["direction"], params))
                        logger.info(
                            f"Opportunity: {symbol} diff={params['diff_percent']:.4f}% "
                            f"dir={params['direction']}"
                        )
            except Exception as e:
                logger.error(f"Error scanning {symbol}: {e}")

        # Sort by price difference (highest first)
        opportunities.sort(key=lambda x: x[1], reverse=True)
        return opportunities

    async def execute_entry(self, symbol: str, params: dict) -> Optional[dict]:
        """
        Execute simultaneous entry orders on both exchanges.

        Args:
            symbol: Trading pair
            params: Trade parameters from risk validation

        Returns:
            Trade info dict or None on failure
        """
        direction = params["direction"]
        leverage = params["leverage"]
        qty_delta = params["quantity_delta"]
        qty_cs = params["quantity_cs"]

        # Determine sides
        if direction == "long_delta_short_cs":
            delta_side = "buy"
            cs_side = "sell"
        else:
            delta_side = "sell"
            cs_side = "buy"

        logger.info(
            f"Executing entry: {symbol} | Delta {delta_side} {qty_delta:.6f} | "
            f"CS {cs_side} {qty_cs:.6f} | Leverage {leverage}x"
        )

        # Execute simultaneously using asyncio.gather
        delta_result, cs_result = await asyncio.gather(
            self.delta.place_order(symbol, delta_side, qty_delta, leverage),
            self.coinswitch.place_order(symbol, cs_side, qty_cs, leverage),
            return_exceptions=True,
        )

        # Handle exceptions from gather
        if isinstance(delta_result, Exception):
            logger.error(f"Delta order failed for {symbol}: {delta_result}")
            delta_result = OrderResult(success=False, error=str(delta_result))
        if isinstance(cs_result, Exception):
            logger.error(f"CoinSwitch order failed for {symbol}: {cs_result}")
            cs_result = OrderResult(success=False, error=str(cs_result))

        # Check results and handle partial fills
        if not delta_result.success and not cs_result.success:
            logger.error(f"Both orders failed for {symbol}")
            return None

        if not delta_result.success:
            # Delta failed - close CS position
            logger.error(f"Delta failed, closing CS: {delta_result.error}")
            await self.coinswitch.close_position(symbol)
            return None

        if not cs_result.success:
            # CS failed - close Delta position
            logger.error(f"CoinSwitch failed, closing Delta: {cs_result.error}")
            await self.delta.close_position(symbol)
            return None

        # Check for partial fills
        delta_partial = await self.risk_manager.handle_partial_fill(
            self.delta, symbol, delta_result.filled_quantity, qty_delta
        )
        cs_partial = await self.risk_manager.handle_partial_fill(
            self.coinswitch, symbol, cs_result.filled_quantity, qty_cs
        )

        if not delta_partial[0] or not cs_partial[0]:
            logger.warning(f"Partial fill handling failed for {symbol}")
            # Emergency close both
            await asyncio.gather(
                self.delta.close_position(symbol),
                self.coinswitch.close_position(symbol),
            )
            return None

        # Record trade in database
        trade_info = {
            "symbol": symbol,
            "direction": direction,
            "delta_entry_price": delta_result.filled_price,
            "cs_entry_price": cs_result.filled_price,
            "delta_side": "long" if delta_side == "buy" else "short",
            "cs_side": "short" if cs_side == "sell" else "long",
            "quantity_delta": delta_result.filled_quantity,
            "quantity_cs": cs_result.filled_quantity,
            "leverage": leverage,
            "notional": params["notional"],
            "entry_time": datetime.now(tz=timezone.utc),
        }

        # Persist to database
        await self._save_trade_entry(trade_info)

        self._active_trades[symbol] = trade_info
        logger.info(f"Entry successful: {symbol} notional={params['notional']:.2f}")
        return trade_info

    async def execute_exit(self, symbol: str) -> Optional[dict]:
        """
        Execute simultaneous exit orders (close positions) on both exchanges.

        Returns:
            Exit trade info dict or None on failure
        """
        if symbol not in self._active_trades:
            logger.warning(f"No active trade to exit for {symbol}")
            return None

        trade_info = self._active_trades[symbol]
        logger.info(f"Executing exit: {symbol}")

        # Close both positions simultaneously
        delta_result, cs_result = await asyncio.gather(
            self.delta.close_position(symbol),
            self.coinswitch.close_position(symbol),
            return_exceptions=True,
        )

        if isinstance(delta_result, Exception):
            delta_result = OrderResult(success=False, error=str(delta_result))
        if isinstance(cs_result, Exception):
            cs_result = OrderResult(success=False, error=str(cs_result))

        exit_info = {
            "symbol": symbol,
            "delta_exit_price": delta_result.filled_price if delta_result.success else 0,
            "cs_exit_price": cs_result.filled_price if cs_result.success else 0,
            "exit_time": datetime.now(tz=timezone.utc),
            "delta_success": delta_result.success,
            "cs_success": cs_result.success,
        }

        # Calculate P&L
        pnl = self._calculate_pnl(trade_info, exit_info)
        exit_info["pnl"] = pnl
        exit_info["entry_info"] = trade_info

        # Update database
        await self._update_trade_exit(symbol, exit_info, pnl)

        # Remove from active trades
        del self._active_trades[symbol]

        if delta_result.success and cs_result.success:
            logger.info(f"Exit successful: {symbol} PnL={pnl['net_profit']:.2f}")
        else:
            logger.error(
                f"Exit partial failure: {symbol} "
                f"Delta={delta_result.success} CS={cs_result.success}"
            )

        return exit_info

    def _calculate_pnl(self, entry: dict, exit_info: dict) -> dict:
        """
        Calculate profit/loss for a completed arbitrage trade.

        PnL = (price spread captured) + funding_received - fees
        """
        direction = entry["direction"]
        delta_entry = entry["delta_entry_price"]
        cs_entry = entry["cs_entry_price"]
        delta_exit = exit_info.get("delta_exit_price", delta_entry)
        cs_exit = exit_info.get("cs_exit_price", cs_entry)
        qty = entry.get("quantity_delta", 0)

        if direction == "long_delta_short_cs":
            # Bought Delta, Sold CS -> profit from Delta rising + CS falling
            delta_pnl = (delta_exit - delta_entry) * qty
            cs_pnl = (cs_entry - cs_exit) * entry.get("quantity_cs", qty)
        else:
            # Sold Delta, Bought CS
            delta_pnl = (delta_entry - delta_exit) * qty
            cs_pnl = (cs_exit - cs_entry) * entry.get("quantity_cs", qty)

        gross_pnl = delta_pnl + cs_pnl

        # Estimated fees (0.05% per side x 4 orders)
        notional = entry.get("notional", 0)
        fees = notional * 0.0005 * 4

        # Funding (simplified - would come from exchange data)
        funding = abs(notional * 0.0001)  # ~0.01% funding

        net_profit = gross_pnl + funding - fees

        return {
            "delta_pnl": delta_pnl,
            "cs_pnl": cs_pnl,
            "gross_pnl": gross_pnl,
            "funding_received": funding,
            "fees_paid": fees,
            "net_profit": net_profit,
        }

    async def _save_trade_entry(self, trade_info: dict):
        """Save a new trade entry to the database."""
        try:
            async with AsyncSessionLocal() as session:
                trade = Trade(
                    coin=trade_info["symbol"],
                    entry_time=trade_info["entry_time"],
                    delta_entry_price=trade_info["delta_entry_price"],
                    coinswitch_entry_price=trade_info["cs_entry_price"],
                    quantity=trade_info.get("quantity_delta", 0),
                    leverage=trade_info["leverage"],
                    notional_value=trade_info["notional"],
                    direction=trade_info["direction"],
                    status=TradeStatus.OPEN,
                )
                session.add(trade)
                await session.commit()
        except Exception as e:
            logger.error(f"Error saving trade entry: {e}")

    async def _update_trade_exit(self, symbol: str, exit_info: dict, pnl: dict):
        """Update trade record with exit data and P&L."""
        try:
            async with AsyncSessionLocal() as session:
                from sqlalchemy import select
                stmt = (
                    select(Trade)
                    .where(Trade.coin == symbol, Trade.status == TradeStatus.OPEN)
                    .order_by(Trade.entry_time.desc())
                    .limit(1)
                )
                result = await session.execute(stmt)
                trade = result.scalar_one_or_none()

                if trade:
                    trade.exit_time = exit_info["exit_time"]
                    trade.delta_exit_price = exit_info["delta_exit_price"]
                    trade.coinswitch_exit_price = exit_info["cs_exit_price"]
                    trade.funding_received = pnl["funding_received"]
                    trade.fees_paid = pnl["fees_paid"]
                    trade.net_profit = pnl["net_profit"]
                    trade.status = TradeStatus.CLOSED
                    await session.commit()
                    logger.info(f"Trade {trade.id} closed: {symbol} PnL={pnl['net_profit']:.2f}")
        except Exception as e:
            logger.error(f"Error updating trade exit: {e}")

    def get_active_trades(self) -> Dict[str, dict]:
        """Return currently active trades."""
        return self._active_trades.copy()

    def has_active_trade(self, symbol: str) -> bool:
        """Check if there's an active trade for a symbol."""
        return symbol in self._active_trades
