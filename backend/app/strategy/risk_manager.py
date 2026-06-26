"""
Risk Manager - Pre-trade and in-trade risk checks.
Enforces capital limits, validates trades, and handles emergency scenarios.

Delta India Integration:
- All balance and notional checks are INR-based
- Delta India uses USD prices (converted to INR via 85.0 multiplier)
- CoinSwitch PRO uses INR prices natively
"""
import time
import logging
from typing import Optional, Tuple

from app.exchanges.base import BaseExchange
from app.config import settings

# Import constants from config to avoid circular import
DELTA_INR_RATE = settings.DELTA_INR_RATE
TARGET_NOTIONAL_INR = settings.TARGET_NOTIONAL_INR

logger = logging.getLogger(__name__)


class RiskManager:
    """
    Enforces risk management rules before and during trades.

    Rules:
    - Price difference must be >= threshold
    - Sufficient balance on both exchanges
    - API connectivity verified
    - Notional values must match
    - Emergency close-all functionality
    - Partial fill handling
    """

    def __init__(self, delta: BaseExchange, coinswitch: BaseExchange):
        self.delta = delta
        self.coinswitch = coinswitch
        self.threshold = settings.PRICE_DIFF_THRESHOLD
        self.capital_ratio = settings.CAPITAL_RATIO
        # Cache connectivity status to avoid checking every cycle
        self._connectivity_ok: Optional[bool] = None
        self._connectivity_msg: str = ""
        self._last_conn_check: float = 0
        self._conn_check_interval: float = 60  # Recheck every 60 seconds

    async def check_connectivity(self) -> Tuple[bool, str]:
        """Verify both exchange APIs are connected and responsive.
        Caches result for _conn_check_interval seconds to avoid hammering APIs.
        """
        now = time.time()
        if self._connectivity_ok is not None and (now - self._last_conn_check) < self._conn_check_interval:
            return self._connectivity_ok, self._connectivity_msg

        try:
            delta_ok = await self.delta.connect()
            if not delta_ok:
                self._connectivity_ok = False
                self._connectivity_msg = "Delta Exchange connection failed"
                self._last_conn_check = now
                return False, self._connectivity_msg
        except Exception as e:
            self._connectivity_ok = False
            self._connectivity_msg = f"Delta Exchange error: {e}"
            self._last_conn_check = now
            return False, self._connectivity_msg

        try:
            cs_ok = await self.coinswitch.connect()
            if not cs_ok:
                self._connectivity_ok = False
                self._connectivity_msg = "CoinSwitch connection failed"
                self._last_conn_check = now
                return False, self._connectivity_msg
        except Exception as e:
            self._connectivity_ok = False
            self._connectivity_msg = f"CoinSwitch error: {e}"
            self._last_conn_check = now
            return False, self._connectivity_msg

        self._connectivity_ok = True
        self._connectivity_msg = "Both exchanges connected"
        self._last_conn_check = now
        return True, self._connectivity_msg

    async def check_balances(self, required_notional_inr: float, leverage: int) -> Tuple[bool, str]:
        """
        Check if both exchanges have sufficient balance for the trade (INR).
        Required margin = notional (INR) / leverage on each side.
        
        Delta balance is in USD - converted to INR using 85.0 multiplier.
        CoinSwitch PRO balance is in INR natively.
        """
        delta_bal = await self.delta.get_balance()
        cs_bal = await self.coinswitch.get_balance()

        required_margin_inr = required_notional_inr / leverage

        # Convert Delta USD balance to INR
        delta_available_inr = delta_bal.get("available", 0) * DELTA_INR_RATE
        cs_available_inr = cs_bal.get("available", 0)  # Already INR

        if delta_available_inr < required_margin_inr:
            return False, (
                f"Delta insufficient balance (INR): ₹{delta_available_inr:.2f} < ₹{required_margin_inr:.2f}"
            )

        if cs_available_inr < required_margin_inr:
            return False, (
                f"CoinSwitch PRO insufficient balance: ₹{cs_available_inr:.2f} < ₹{required_margin_inr:.2f}"
            )

        return True, f"Sufficient balance on both exchanges (₹{required_margin_inr:.2f} margin required)"

    async def check_price_difference(
        self, symbol: str, delta_usd_price: float, cs_inr_price: float
    ) -> Tuple[bool, float, str]:
        """
        Verify INR-normalized price difference meets minimum threshold.
        
        Converts Delta USD price to INR using 85.0 multiplier before comparison.

        Returns:
            (passes, diff_percent, direction)
            direction: "long_delta_short_cs" or "short_delta_long_cs"
        """
        if delta_usd_price <= 0 or cs_inr_price <= 0:
            return False, 0.0, "Invalid prices"

        # Convert Delta USD to INR
        delta_inr_price = delta_usd_price * DELTA_INR_RATE

        diff_percent = abs(delta_inr_price - cs_inr_price) / min(delta_inr_price, cs_inr_price) * 100

        if diff_percent < self.threshold:
            return False, diff_percent, f"Spread {diff_percent:.4f}% below threshold {self.threshold}%"

        # Determine direction
        if delta_inr_price < cs_inr_price:
            direction = "long_delta_short_cs"  # Buy cheap (Delta), sell expensive (CoinSwitch)
        else:
            direction = "short_delta_long_cs"  # Sell expensive (Delta), buy cheap (CoinSwitch)

        return True, diff_percent, direction

    async def calculate_position_size(self) -> Tuple[float, int]:
        """
        Calculate the desired notional value in INR and optimal leverage.
        
        Returns:
            (notional_inr, leverage)
            - Target notional: ₹2000 INR
            - Leverage: 5x (CoinSwitch PRO max)
        """
        notional_inr = TARGET_NOTIONAL_INR
        leverage = 5
        return notional_inr, leverage

    def calculate_quantity_for_notional(self, notional_inr: float, price_inr: float) -> float:
        """
        Calculate order quantity from INR notional value and INR price.
        
        Quantity = Notional (INR) / Price (INR)
        """
        if price_inr <= 0:
            return 0.0
        return notional_inr / price_inr

    async def validate_trade(
        self,
        symbol: str,
        delta_usd_price: float,
        cs_inr_price: float,
    ) -> Tuple[bool, str, dict]:
        """
        Full pre-trade validation with INR normalization.

        Returns:
            (is_valid, reason, trade_params)
            trade_params contains: direction, notional_inr, leverage, quantity_delta, quantity_cs, spread_percent
        """
        # 1. Check connectivity
        conn_ok, conn_msg = await self.check_connectivity()
        if not conn_ok:
            return False, conn_msg, {}

        # 2. Check INR-normalized price difference
        passes, spread_percent, direction = await self.check_price_difference(
            symbol, delta_usd_price, cs_inr_price
        )
        if not passes:
            return False, f"{symbol}: {spread_percent}", {}

        # 3. Calculate position size (fixed ₹2000 INR)
        notional_inr, leverage = await self.calculate_position_size()

        # 4. Check balances
        bal_ok, bal_msg = await self.check_balances(notional_inr, leverage)
        if not bal_ok:
            return False, bal_msg, {}

        # 5. Calculate quantities for each exchange
        delta_inr_price = delta_usd_price * DELTA_INR_RATE
        qty_delta = self.calculate_quantity_for_notional(notional_inr, delta_inr_price)
        qty_cs = self.calculate_quantity_for_notional(notional_inr, cs_inr_price)

        if qty_delta <= 0 or qty_cs <= 0:
            return False, "Calculated quantity is zero", {}

        # 6. Verify notional matching (within 0.5% tolerance)
        actual_notional_delta = qty_delta * delta_inr_price
        actual_notional_cs = qty_cs * cs_inr_price
        notional_diff = abs(actual_notional_delta - actual_notional_cs) / max(actual_notional_delta, actual_notional_cs)

        if notional_diff > 0.005:
            return False, f"Notional mismatch: {notional_diff*100:.2f}%", {}

        trade_params = {
            "direction": direction,
            "notional_inr": notional_inr,
            "leverage": leverage,
            "quantity_delta": qty_delta,
            "quantity_cs": qty_cs,
            "spread_percent": spread_percent,
            "actual_notional_delta_inr": actual_notional_delta,
            "actual_notional_cs_inr": actual_notional_cs,
        }

        return True, "Trade validated (INR)", trade_params

    async def emergency_close_all(self) -> Tuple[bool, str]:
        """
        Emergency close all open positions on both exchanges.
        Used for panic button / risk limit breach.
        """
        errors = []

        # Close Delta positions
        try:
            delta_positions = await self.delta.get_open_positions()
            for pos in delta_positions:
                result = await self.delta.close_position(pos.symbol)
                if not result.success:
                    errors.append(f"Delta {pos.symbol}: {result.error}")
                else:
                    logger.info(f"Emergency closed Delta position: {pos.symbol}")
        except Exception as e:
            errors.append(f"Delta close error: {e}")

        # Close CoinSwitch positions
        try:
            cs_positions = await self.coinswitch.get_open_positions()
            for pos in cs_positions:
                result = await self.coinswitch.close_position(pos.symbol)
                if not result.success:
                    errors.append(f"CoinSwitch {pos.symbol}: {result.error}")
                else:
                    logger.info(f"Emergency closed CoinSwitch position: {pos.symbol}")
        except Exception as e:
            errors.append(f"CoinSwitch close error: {e}")

        if errors:
            msg = "Partial close: " + "; ".join(errors)
            logger.error(f"Emergency close errors: {msg}")
            return False, msg

        logger.info("Emergency close: All positions closed successfully")
        return True, "All positions closed"

    async def handle_partial_fill(
        self,
        exchange: BaseExchange,
        symbol: str,
        filled_qty: float,
        requested_qty: float,
    ) -> Tuple[bool, str]:
        """
        Handle partial order fills. Strategy: close the partial position to avoid imbalance.
        """
        if filled_qty >= requested_qty * 0.95:
            # Within 5% - acceptable fill
            return True, f"Acceptable fill: {filled_qty}/{requested_qty}"

        # Partial fill - close to avoid notional mismatch
        logger.warning(
            f"Partial fill on {symbol}: {filled_qty}/{requested_qty}. Closing partial position."
        )
        result = await exchange.close_position(symbol)
        if result.success:
            return True, f"Closed partial position on {symbol}"
        return False, f"Failed to close partial position: {result.error}"
