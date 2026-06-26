"""
CoinSwitch Pro Futures API adapter.
Connects to CoinSwitch India's perpetual futures trading API.
Uses Ed25519 signature authentication.
"""
import time
import json
import logging
import urllib.parse
from typing import Dict, List, Optional
from datetime import datetime, timezone

import httpx
from cryptography.hazmat.primitives.asymmetric import ed25519

from app.exchanges.base import BaseExchange, Position, OrderResult
from app.config import settings

logger = logging.getLogger(__name__)


class CoinSwitch(BaseExchange):
    """
    Real CoinSwitch Pro adapter for USDT-margined perpetual futures.
    - Authentication: Ed25519 signature
    - Base URL: https://coinswitch.co
    - Exchange: EXCHANGE_2 (futures)
    """

    EXCHANGE_ID = "EXCHANGE_2"

    # Map Delta symbols (BTCUSD) -> CoinSwitch symbols (BTCUSDT)
    @staticmethod
    def _to_cs_symbol(delta_symbol: str) -> str:
        """Convert Delta symbol BTCUSD -> CoinSwitch BTCUSDT."""
        if delta_symbol.endswith("USD"):
            return delta_symbol + "T"  # BTCUSD -> BTCUSDT
        if delta_symbol.endswith("USDT"):
            return delta_symbol
        return delta_symbol + "USDT"

    @staticmethod
    def _to_delta_symbol(cs_symbol: str) -> str:
        """Convert CoinSwitch symbol BTCUSDT -> Delta BTCUSD."""
        cs_upper = cs_symbol.upper()
        if cs_upper.endswith("USDT"):
            return cs_upper[:-1]  # BTCUSDT -> BTCUSD
        return cs_upper

    def __init__(self):
        self.api_key = settings.COINSWITCH_API_KEY
        self.secret_key = settings.COINSWITCH_API_SECRET
        self.base_url = settings.COINSWITCH_BASE_URL
        self._client: Optional[httpx.AsyncClient] = None
        self._instrument_info: Optional[Dict] = None
        self._private_key: Optional[ed25519.Ed25519PrivateKey] = None

    def _get_private_key(self) -> ed25519.Ed25519PrivateKey:
        """Lazily load the Ed25519 private key from hex secret."""
        if self._private_key is None:
            secret_bytes = bytes.fromhex(self.secret_key)
            self._private_key = ed25519.Ed25519PrivateKey.from_private_bytes(secret_bytes)
        return self._private_key

    def _sign_request(self, method: str, path: str, params: Optional[Dict] = None):
        """
        Build Ed25519-signed headers for an authenticated CoinSwitch request.
        signed_message = METHOD + decoded_path + epoch_ms
        """
        method = method.upper()
        if params:
            sep = "&" if "?" in path else "?"
            path = path + sep + urllib.parse.urlencode(params)

        decoded_path = urllib.parse.unquote_plus(path)
        epoch = str(int(time.time() * 1000))
        message = method + decoded_path + epoch

        private_key = self._get_private_key()
        signature = private_key.sign(message.encode("utf-8")).hex()

        headers = {
            "Content-Type": "application/json",
            "X-AUTH-APIKEY": self.api_key,
            "X-AUTH-SIGNATURE": signature,
            "X-AUTH-EPOCH": epoch,
        }
        return headers, decoded_path

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={"Content-Type": "application/json"},
                timeout=30.0,
            )
        return self._client

    async def _request(self, method: str, path: str, params: Optional[Dict] = None,
                       data: Optional[Dict] = None) -> Dict:
        """Make an authenticated request to CoinSwitch API."""
        client = await self._get_client()
        headers, signed_path = self._sign_request(method, path, params)

        try:
            if method.upper() == "GET":
                response = await client.get(signed_path, headers=headers)
            elif method.upper() == "POST":
                response = await client.post(signed_path, headers=headers, json=data or {})
            elif method.upper() == "DELETE":
                response = await client.request("DELETE", signed_path, headers=headers, json=data)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status()
            result = response.json()
            return result.get("data", result)
        except httpx.HTTPStatusError as e:
            body = ""
            try:
                body = e.response.text
            except Exception:
                pass
            logger.error(f"CoinSwitch HTTP error {method} {path}: {e.response.status_code} {body}")
            return {"error": f"HTTP {e.response.status_code}", "detail": body}
        except Exception as e:
            logger.error(f"CoinSwitch request error {method} {path}: {e}")
            return {"error": str(e)}

    async def connect(self) -> bool:
        """Verify API connection by fetching wallet balance."""
        try:
            result = await self._request("GET", "/trade/api/v2/futures/wallet_balance")
            if "error" in result:
                logger.error(f"CoinSwitch connection failed: {result}")
                return False
            logger.info("Connected to CoinSwitch Pro successfully")
            return True
        except Exception as e:
            logger.error(f"CoinSwitch connection failed: {e}")
            return False

    async def get_balance(self) -> Dict[str, float]:
        """Get futures wallet balance."""
        try:
            result = await self._request("GET", "/trade/api/v2/futures/wallet_balance")
            if "error" in result:
                logger.error(f"CoinSwitch balance error: {result}")
                return {"available": 0.0, "total": 0.0, "currency": "USDT"}

            base_assets = result.get("base_asset_balances", [])
            for asset in base_assets:
                if asset.get("base_asset", "").upper() == "USDT":
                    balances = asset.get("balances", {})
                    return {
                        "available": float(balances.get("total_available_balance", 0)),
                        "total": float(balances.get("total_balance", 0)),
                        "currency": "USDT",
                    }

            # Fallback: try to get from first balance entry
            if base_assets:
                balances = base_assets[0].get("balances", {})
                return {
                    "available": float(balances.get("total_available_balance", 0)),
                    "total": float(balances.get("total_balance", 0)),
                    "currency": "USDT",
                }
            return {"available": 0.0, "total": 0.0, "currency": "USDT"}
        except Exception as e:
            logger.error(f"Error fetching CoinSwitch balance: {e}")
            return {"available": 0.0, "total": 0.0, "currency": "USDT"}

    async def _ensure_instrument_info(self) -> Dict:
        """Fetch and cache instrument info for all symbols."""
        if self._instrument_info is None:
            result = await self._request(
                "GET", "/trade/api/v2/futures/instrument_info",
                params={"exchange": self.EXCHANGE_ID}
            )
            if "error" not in result:
                self._instrument_info = result
            else:
                logger.error(f"Failed to fetch CoinSwitch instrument info: {result}")
                self._instrument_info = {}
        return self._instrument_info

    async def get_supported_symbols(self) -> List[str]:
        """Get list of supported perpetual futures symbols (in Delta naming)."""
        try:
            info = await self._ensure_instrument_info()
            # Convert CoinSwitch symbols (BTCUSDT) to Delta format (BTCUSD)
            symbols = []
            for cs_symbol, details in info.items():
                if details.get("status") == "TRADING":
                    delta_sym = self._to_delta_symbol(cs_symbol)
                    symbols.append(delta_sym)
            return symbols
        except Exception as e:
            logger.error(f"Error fetching CoinSwitch symbols: {e}")
            return []

    async def get_price(self, symbol: str) -> float:
        """Get current mark price for a symbol."""
        try:
            cs_symbol = self._to_cs_symbol(symbol)
            result = await self._request(
                "GET", "/trade/api/v2/futures/ticker",
                params={"exchange": self.EXCHANGE_ID, "symbol": cs_symbol.lower()}
            )
            if "error" in result:
                logger.error(f"CoinSwitch price error for {symbol}: {result}")
                return 0.0
            return float(result.get("mark_price", 0))
        except Exception as e:
            logger.error(f"Error fetching CoinSwitch price for {symbol}: {e}")
            return 0.0

    async def get_all_prices(self) -> Dict[str, float]:
        """Get prices for all symbols via all-pairs ticker."""
        try:
            result = await self._request(
                "GET", "/trade/api/v2/futures/all-pairs/ticker",
                params={"exchange": self.EXCHANGE_ID}
            )
            if "error" in result:
                logger.error(f"CoinSwitch all-prices error: {result}")
                return {}
            prices = {}
            for cs_symbol, ticker in result.items():
                delta_sym = self._to_delta_symbol(cs_symbol)
                prices[delta_sym] = float(ticker.get("mark_price", 0))
            return prices
        except Exception as e:
            logger.error(f"Error fetching all CoinSwitch prices: {e}")
            return {}

    async def get_funding_rate(self, symbol: str) -> float:
        """Get current funding rate for a symbol."""
        try:
            cs_symbol = self._to_cs_symbol(symbol)
            result = await self._request(
                "GET", "/trade/api/v2/futures/ticker",
                params={"exchange": self.EXCHANGE_ID, "symbol": cs_symbol.lower()}
            )
            if "error" in result:
                return 0.0
            return float(result.get("funding_rate", 0))
        except Exception as e:
            logger.error(f"Error fetching CoinSwitch funding rate for {symbol}: {e}")
            return 0.0

    async def get_next_funding_time(self, symbol: str) -> Optional[datetime]:
        """Get next funding settlement timestamp."""
        try:
            cs_symbol = self._to_cs_symbol(symbol)
            result = await self._request(
                "GET", "/trade/api/v2/futures/ticker",
                params={"exchange": self.EXCHANGE_ID, "symbol": cs_symbol.lower()}
            )
            if "error" in result:
                return None
            ts_ms = result.get("next_funding_timestamp", 0)
            if ts_ms:
                return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
            return None
        except Exception as e:
            logger.error(f"Error fetching CoinSwitch funding time for {symbol}: {e}")
            return None

    async def get_max_leverage(self, symbol: str) -> int:
        """Get maximum leverage for a symbol."""
        try:
            info = await self._ensure_instrument_info()
            cs_symbol = self._to_cs_symbol(symbol)
            # Try both upper and lower case keys
            inst = info.get(cs_symbol) or info.get(cs_symbol.upper()) or info.get(cs_symbol.lower())
            if inst:
                return int(inst.get("max_leverage", 25))
            return 25  # Default
        except Exception:
            return 25

    async def set_leverage(self, symbol: str, leverage: int) -> bool:
        """Set leverage for a trading pair."""
        try:
            cs_symbol = self._to_cs_symbol(symbol)
            result = await self._request("POST", "/trade/api/v2/futures/leverage", data={
                "symbol": cs_symbol.lower(),
                "exchange": self.EXCHANGE_ID,
                "leverage": leverage,
            })
            if "error" in result:
                logger.warning(f"CoinSwitch set_leverage failed for {symbol}: {result}")
                return False
            logger.info(f"CoinSwitch: Set leverage {leverage}x for {symbol}")
            return True
        except Exception as e:
            logger.error(f"Error setting CoinSwitch leverage for {symbol}: {e}")
            return False

    async def place_order(self, symbol: str, side: str, quantity: float,
                          leverage: int) -> OrderResult:
        """Place a market order on CoinSwitch futures."""
        try:
            cs_symbol = self._to_cs_symbol(symbol)

            # Set leverage before placing order
            await self.set_leverage(symbol, leverage)

            result = await self._request("POST", "/trade/api/v2/futures/order", data={
                "symbol": cs_symbol.lower(),
                "exchange": self.EXCHANGE_ID,
                "side": side.upper(),
                "order_type": "MARKET",
                "quantity": quantity,
            })

            if "error" in result:
                return OrderResult(success=False, error=str(result))

            order_id = result.get("order_id", "")
            exec_qty = float(result.get("exec_quantity", 0))
            avg_price = float(result.get("avg_execution_price", 0))
            status = result.get("status", "")

            # If order is RAISED, we need to poll for execution
            if status == "RAISED":
                # Brief wait then check status
                import asyncio
                await asyncio.sleep(0.5)
                order_result = await self._request(
                    "GET", "/trade/api/v2/futures/order",
                    params={"order_id": order_id}
                )
                if "error" not in order_result:
                    exec_qty = float(order_result.get("exec_quantity", exec_qty))
                    avg_price = float(order_result.get("avg_execution_price", avg_price))
                    status = order_result.get("status", status)

            if status in ("EXECUTED", "PARTIALLY_EXECUTED"):
                logger.info(
                    f"CoinSwitch: {side.upper()} {quantity} {symbol} @ {avg_price:.2f} "
                    f"(status: {status})"
                )
                return OrderResult(
                    success=True,
                    order_id=order_id,
                    filled_quantity=exec_qty if exec_qty > 0 else quantity,
                    filled_price=avg_price,
                )
            else:
                return OrderResult(
                    success=False,
                    error=f"Order status: {status}",
                    order_id=order_id,
                )
        except Exception as e:
            logger.error(f"CoinSwitch order error for {symbol}: {e}")
            return OrderResult(success=False, error=str(e))

    async def close_position(self, symbol: str) -> OrderResult:
        """Close an existing position by placing a reduce-only market order."""
        try:
            positions = await self.get_open_positions()
            pos = None
            for p in positions:
                if p.symbol == symbol:
                    pos = p
                    break

            if not pos:
                return OrderResult(success=True, error="No position to close")

            close_side = "SELL" if pos.side == "long" else "BUY"
            cs_symbol = self._to_cs_symbol(symbol)

            result = await self._request("POST", "/trade/api/v2/futures/order", data={
                "symbol": cs_symbol.lower(),
                "exchange": self.EXCHANGE_ID,
                "side": close_side,
                "order_type": "MARKET",
                "quantity": pos.quantity,
                "reduce_only": True,
            })

            if "error" in result:
                return OrderResult(success=False, error=str(result))

            order_id = result.get("order_id", "")
            logger.info(f"CoinSwitch: Closed {symbol} position (order: {order_id})")
            return OrderResult(success=True, order_id=order_id)
        except Exception as e:
            logger.error(f"Error closing CoinSwitch position for {symbol}: {e}")
            return OrderResult(success=False, error=str(e))

    async def get_open_positions(self) -> List[Position]:
        """Get all currently open positions."""
        try:
            # CoinSwitch requires symbol param for positions endpoint
            # We need to check each known symbol or use instrument info
            info = await self._ensure_instrument_info()
            all_positions = []

            for cs_symbol in info.keys():
                result = await self._request(
                    "GET", "/trade/api/v2/futures/positions",
                    params={"exchange": self.EXCHANGE_ID, "symbol": cs_symbol.lower()}
                )
                if "error" in result or not isinstance(result, list):
                    continue

                for pos_data in result:
                    if pos_data.get("status") != "OPEN":
                        continue
                    delta_sym = self._to_delta_symbol(cs_symbol)
                    all_positions.append(Position(
                        symbol=delta_sym,
                        side="long" if pos_data.get("position_side", "").upper() == "LONG" else "short",
                        quantity=float(pos_data.get("position_size", 0)),
                        entry_price=float(pos_data.get("avg_entry_price", 0)),
                        current_price=float(pos_data.get("mark_price", 0)),
                        unrealized_pnl=float(pos_data.get("unrealised_pnl", 0)),
                        leverage=int(pos_data.get("leverage", 1)),
                    ))

            return all_positions
        except Exception as e:
            logger.error(f"Error fetching CoinSwitch positions: {e}")
            return []

    async def close(self):
        """Cleanup resources."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
        logger.info("CoinSwitch: Closed")
