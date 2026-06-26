"""
Delta Exchange API client implementation.
Uses REST API with HMAC-SHA256 authentication.
API Docs: https://docs.delta.exchange/
"""
import hashlib
import hmac
import time
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime, timezone

import httpx

from app.config import settings
from app.exchanges.base import BaseExchange, Position, OrderResult

logger = logging.getLogger(__name__)


class DeltaExchange(BaseExchange):
    """
    Delta Exchange REST API client for perpetual futures trading.
    Handles authentication, order placement, and market data retrieval.
    """

    def __init__(self):
        self.base_url = settings.DELTA_BASE_URL.rstrip("/")
        self.api_key = settings.DELTA_API_KEY
        self.api_secret = settings.DELTA_API_SECRET
        self._client: Optional[httpx.AsyncClient] = None
        self._symbols_cache: List[str] = []
        self._product_map: Dict[str, int] = {}  # symbol -> product_id

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client with auth headers."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={
                    "api-key": self.api_key,
                    "Content-Type": "application/json",
                    "User-Agent": "ArbitrageBot/1.0",
                },
                timeout=30.0,
            )
        return self._client

    def _sign_request(self, method: str, endpoint: str, query_string: str = "", payload: str = "") -> Dict[str, str]:
        """Generate HMAC-SHA256 signature headers for authenticated requests.
        Signature = HMAC-SHA256(secret, method + timestamp + path + query_string + body)
        """
        timestamp = str(int(time.time()))
        signature_string = method + timestamp + endpoint + query_string + payload
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            signature_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return {
            "signature": signature,
            "timestamp": timestamp,
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        authenticated: bool = True,
    ) -> Dict:
        """Make an API request with optional authentication."""
        client = await self._get_client()
        headers = {}

        if authenticated:
            payload = json.dumps(data) if data else ""
            # Build query string for signature (must match what httpx sends)
            query_string = ""
            if params:
                query_string = "&".join(f"{k}={v}" for k, v in sorted(params.items()))
            sig_headers = self._sign_request(method, endpoint, query_string, payload)
            headers.update(sig_headers)

        try:
            if method == "GET":
                resp = await client.get(endpoint, params=params, headers=headers)
            elif method == "POST":
                resp = await client.post(endpoint, json=data, headers=headers)
            elif method == "PUT":
                resp = await client.put(endpoint, json=data, headers=headers)
            elif method == "DELETE":
                resp = await client.delete(endpoint, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"Delta API HTTP error {endpoint}: {e.response.status_code} {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Delta API request error {endpoint}: {e}")
            raise

    async def connect(self) -> bool:
        """Verify API connection by fetching wallet balances."""
        try:
            result = await self._request("GET", "/v2/wallet/balances", authenticated=True)
            if result.get("success"):
                logger.info("Connected to Delta Exchange successfully")
                return True
            logger.error(f"Delta Exchange connection failed: {result.get('error', 'unknown')}")
            return False
        except Exception as e:
            logger.error(f"Delta Exchange connection failed: {e}")
            return False

    async def get_balance(self) -> Dict[str, float]:
        """Get account wallet balance."""
        try:
            result = await self._request("GET", "/v2/wallet/balances", authenticated=True)
            balances = result.get("result", [])
            # Find USDT balance (or primary currency)
            for bal in balances:
                asset = bal.get("asset_symbol", "")
                if asset in ("USDT", "USDC", "USD"):
                    return {
                        "available": float(bal.get("available_balance", 0)),
                        "total": float(bal.get("balance", 0)),
                        "currency": asset,
                    }
            # Fallback to first balance
            if balances:
                b = balances[0]
                return {
                    "available": float(b.get("available_balance", 0)),
                    "total": float(b.get("balance", 0)),
                    "currency": b.get("asset_symbol", "USD"),
                }
            return {"available": 0.0, "total": 0.0, "currency": "USD"}
        except Exception as e:
            logger.error(f"Error fetching Delta balance: {e}")
            return {"available": 0.0, "total": 0.0, "currency": "USD"}

    async def get_price(self, symbol: str) -> float:
        """Get current mark price for a symbol."""
        try:
            product_id = await self._get_product_id(symbol)
            if not product_id:
                return 0.0
            result = await self._request(
                "GET", f"/v2/tickers/{product_id}", authenticated=False
            )
            ticker = result.get("result", {})
            return float(ticker.get("mark_price", 0))
        except Exception as e:
            logger.error(f"Error fetching Delta price for {symbol}: {e}")
            return 0.0

    async def get_all_prices(self) -> Dict[str, float]:
        """Get mark prices for all perpetual contracts."""
        try:
            result = await self._request("GET", "/v2/tickers", authenticated=False)
            tickers = result.get("result", [])
            prices = {}
            for t in tickers:
                symbol = t.get("symbol", "")
                mark_price = t.get("mark_price")
                if symbol and mark_price:
                    prices[symbol] = float(mark_price)
            return prices
        except Exception as e:
            logger.error(f"Error fetching all Delta prices: {e}")
            return {}

    async def get_funding_rate(self, symbol: str) -> float:
        """Get current funding rate for a perpetual contract."""
        try:
            product_id = await self._get_product_id(symbol)
            if not product_id:
                return 0.0
            result = await self._request(
                "GET", f"/v2/tickers/{product_id}", authenticated=False
            )
            ticker = result.get("result", {})
            return float(ticker.get("funding_rate", 0))
        except Exception as e:
            logger.error(f"Error fetching Delta funding rate for {symbol}: {e}")
            return 0.0

    async def get_next_funding_time(self, symbol: str) -> Optional[datetime]:
        """Get next funding settlement time."""
        try:
            product_id = await self._get_product_id(symbol)
            if not product_id:
                return None
            result = await self._request(
                "GET", f"/v2/tickers/{product_id}", authenticated=False
            )
            ticker = result.get("result", {})
            # Delta returns funding time as unix timestamp
            funding_timestamp = ticker.get("next_funding_realization")
            if funding_timestamp:
                return datetime.fromtimestamp(int(funding_timestamp), tz=timezone.utc)
            return None
        except Exception as e:
            logger.error(f"Error fetching next funding time for {symbol}: {e}")
            return None

    async def get_max_leverage(self, symbol: str) -> int:
        """Get maximum available leverage for a symbol."""
        try:
            product_id = await self._get_product_id(symbol)
            if not product_id:
                return 1
            result = await self._request(
                "GET", f"/v2/products/{product_id}", authenticated=False
            )
            product = result.get("result", {})
            max_leverage = product.get("max_leverage", 10)
            return int(max_leverage)
        except Exception as e:
            logger.error(f"Error fetching max leverage for {symbol}: {e}")
            return 10  # Conservative default

    async def get_supported_symbols(self) -> List[str]:
        """Get all supported perpetual futures symbols."""
        if self._symbols_cache:
            return self._symbols_cache
        try:
            result = await self._request("GET", "/v2/products", authenticated=False)
            products = result.get("result", [])
            symbols = []
            for p in products:
                if p.get("contract_type") == "perpetual_futures":
                    symbol = p.get("symbol", "")
                    if symbol:
                        symbols.append(symbol)
                        self._product_map[symbol] = p["id"]
            self._symbols_cache = symbols
            return symbols
        except Exception as e:
            logger.error(f"Error fetching Delta supported symbols: {e}")
            return []

    async def _get_product_id(self, symbol: str) -> Optional[int]:
        """Get product ID from symbol, using cache or API."""
        if symbol in self._product_map:
            return self._product_map[symbol]
        # Refresh cache
        await self.get_supported_symbols()
        return self._product_map.get(symbol)

    async def set_leverage(self, symbol: str, leverage: int) -> bool:
        """Set leverage for a trading pair."""
        try:
            product_id = await self._get_product_id(symbol)
            if not product_id:
                return False
            await self._request(
                "POST",
                "/v2/positions/change_margin",
                data={
                    "product_id": product_id,
                    "leverage": str(leverage),
                },
            )
            logger.info(f"Set leverage {leverage}x for {symbol} on Delta")
            return True
        except Exception as e:
            logger.error(f"Error setting leverage for {symbol}: {e}")
            return False

    async def place_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        leverage: int,
    ) -> OrderResult:
        """
        Place a market order on Delta Exchange.
        Maps 'buy'/'sell' to Delta's order side convention.
        """
        try:
            product_id = await self._get_product_id(symbol)
            if not product_id:
                return OrderResult(success=False, error=f"Unknown symbol: {symbol}")

            # Set leverage first
            await self.set_leverage(symbol, leverage)

            # Delta uses "buy" and "sell" sides directly
            order_data = {
                "product_id": product_id,
                "size": int(quantity),  # Delta uses contract size
                "side": side,
                "order_type": "market_order",
                "time_in_force": "ioc",  # Immediate or cancel
            }

            result = await self._request("POST", "/v2/orders", data=order_data)
            order = result.get("result", {})

            return OrderResult(
                success=order.get("state") in ("closed", "open"),
                order_id=str(order.get("id", "")),
                filled_quantity=float(order.get("filled_size", 0)),
                filled_price=float(order.get("average_fill_price", 0)),
            )
        except Exception as e:
            logger.error(f"Error placing order on Delta for {symbol}: {e}")
            return OrderResult(success=False, error=str(e))

    async def close_position(self, symbol: str) -> OrderResult:
        """Close an existing position by placing an opposite market order."""
        try:
            positions = await self.get_open_positions()
            position = next((p for p in positions if p.symbol == symbol), None)
            if not position:
                return OrderResult(success=True, error="No position to close")

            # Close by placing opposite side order
            close_side = "sell" if position.side == "long" else "buy"
            return await self.place_order(
                symbol=symbol,
                side=close_side,
                quantity=position.quantity,
                leverage=position.leverage,
            )
        except Exception as e:
            logger.error(f"Error closing position on Delta for {symbol}: {e}")
            return OrderResult(success=False, error=str(e))

    async def get_open_positions(self) -> List[Position]:
        """Get all open positions."""
        try:
            result = await self._request("GET", "/v2/positions", authenticated=True)
            positions_data = result.get("result", [])
            positions = []
            for p in positions_data:
                if float(p.get("size", 0)) == 0:
                    continue
                side = "long" if int(p.get("size", 0)) > 0 else "short"
                positions.append(
                    Position(
                        symbol=p.get("symbol", ""),
                        side=side,
                        quantity=abs(float(p.get("size", 0))),
                        entry_price=float(p.get("entry_price", 0)),
                        current_price=float(p.get("mark_price", 0)),
                        unrealized_pnl=float(p.get("unrealized_pnl", 0)),
                        leverage=int(p.get("leverage", 1)),
                    )
                )
            return positions
        except Exception as e:
            logger.error(f"Error fetching Delta positions: {e}")
            return []

    async def close(self):
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
