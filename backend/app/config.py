"""
Application configuration loaded from environment variables.
Uses pydantic-settings for validation and type coercion.
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

# Resolve .env path relative to this file's directory (backend/)
_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ENV_FILE = str(_BACKEND_DIR / ".env")


class Settings(BaseSettings):
    """All application settings loaded from .env file or environment variables."""

    # Delta Exchange
    DELTA_API_KEY: str = ""
    DELTA_API_SECRET: str = ""
    DELTA_BASE_URL: str = "https://api.india.delta.exchange"

    # CoinSwitch Pro (India)
    COINSWITCH_API_KEY: str = ""
    COINSWITCH_API_SECRET: str = ""
    COINSWITCH_BASE_URL: str = "https://coinswitch.co"

    # Telegram
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./arbitrage.db"

    # Trading Parameters
    DELTA_INR_RATE: float = 85.0  # Fixed multiplier: 1 USD = 85.0 INR for Delta India
    PRICE_DIFF_THRESHOLD: float = 0.20  # Minimum price difference % (legacy)
    FUNDING_RATE_SPREAD_THRESHOLD: float = 0.30  # Minimum funding rate spread % (NEW)
    CAPITAL_RATIO: float = 0.30  # 30% of portfolio per trade
    TARGET_NOTIONAL_INR: float = 2000.0  # Target notional in INR (₹400 × 5x leverage)
    FUNDING_ENTRY_WINDOW_MINUTES: int = 5  # Open positions T-5min before funding
    FUNDING_EXIT_WINDOW_MINUTES: int = 5  # Close positions T+5min after funding

    # Server
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000

    class Config:
        env_file = _ENV_FILE
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
