"""
Telegram Notification Sender.
Sends trade alerts, error notifications, and daily summaries via Telegram Bot API.
"""
import logging
from typing import Optional

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """
    Sends notifications to a Telegram chat via Bot API.

    Events:
    - Trade opened
    - Trade closed (with P&L)
    - Errors
    - Daily profit summary
    - Bot status changes
    """

    def __init__(self):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.chat_id = settings.TELEGRAM_CHAT_ID
        self._enabled = bool(self.bot_token and self.chat_id)
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    async def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """Send a text message to the configured Telegram chat."""
        if not self._enabled:
            logger.debug(f"Telegram disabled, skipping: {text[:50]}")
            return False

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self.base_url}/sendMessage",
                    json={
                        "chat_id": self.chat_id,
                        "text": text,
                        "parse_mode": parse_mode,
                        "disable_web_page_preview": True,
                    },
                )
                if resp.status_code == 200:
                    return True
                logger.error(f"Telegram send failed: {resp.status_code} {resp.text}")
                return False
        except Exception as e:
            logger.error(f"Telegram send error: {e}")
            return False

    async def send_trade_opened(
        self,
        symbol: str,
        direction: str,
        spread_percent: float,
        leverage: int,
        notional_inr: float,
    ):
        """Send notification when a trade is opened."""
        dir_emoji = "\u2191\u2193" if "long_delta" in direction else "\u2193\u2191"
        text = (
            f"<b>Trade Opened</b> {dir_emoji}\n\n"
            f"Coin: <b>{symbol}</b>\n"
            f"Direction: {direction.replace('_', ' ').title()}\n"
            f"INR Spread: <b>{spread_percent:.4f}%</b>\n"
            f"Leverage: {leverage}x\n"
            f"Notional: ₹{notional_inr:,.2f}\n"
            f"Delta: {'LONG' if 'long_delta' in direction else 'SHORT'}\n"
            f"CoinSwitch PRO: {'SHORT' if 'long_delta' in direction else 'LONG'}"
        )
        await self.send_message(text)

    async def send_trade_closed(
        self,
        symbol: str,
        net_profit_inr: float,
        pnl_breakdown: dict,
    ):
        """Send notification when a trade is closed."""
        emoji = "\u2705" if net_profit_inr >= 0 else "\u274c"
        text = (
            f"<b>Trade Closed</b> {emoji}\n\n"
            f"Coin: <b>{symbol}</b>\n"
            f"Net Profit: <b>₹{net_profit_inr:,.2f}</b>\n"
            f"Gross PnL: ₹{pnl_breakdown.get('gross_pnl_inr', 0):,.2f}\n"
            f"Funding: ₹{pnl_breakdown.get('funding_received_inr', 0):,.2f}\n"
            f"Fees: ₹{pnl_breakdown.get('fees_paid_inr', 0):,.2f}"
        )
        await self.send_message(text)

    async def send_error(self, error_msg: str):
        """Send error notification."""
        text = f"\u26a0\ufe0f <b>Bot Error</b>\n\n{error_msg}"
        await self.send_message(text)

    async def send_daily_summary(self, profit_inr: float, trade_count: int):
        """Send end-of-day profit summary."""
        emoji = "\U0001f4c8" if profit_inr >= 0 else "\U0001f4c9"
        text = (
            f"{emoji} <b>Daily Summary</b>\n\n"
            f"Date: Today\n"
            f"Total Trades: {trade_count}\n"
            f"Daily Profit: <b>₹{profit_inr:,.2f}</b>\n"
            f"Status: {'Profitable' if profit_inr >= 0 else 'Loss'}"
        )
        await self.send_message(text)
