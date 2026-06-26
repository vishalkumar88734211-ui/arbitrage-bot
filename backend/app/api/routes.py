"""
FastAPI REST endpoints and WebSocket handler for the dashboard.
Provides portfolio data, trade history, running trades, and bot controls.
"""
import asyncio
import logging
from typing import List

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.database import get_db
from app.models import Trade, TradeStatus
from app.schemas import (
    PortfolioResponse,
    TradeResponse,
    RunningTradeResponse,
    BotStatusResponse,
    BotActionResponse,
)
from app.bot.state import bot_state, BotStatus

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")

# Reference to bot engine (set by main.py on startup)
_bot_engine = None


def set_bot_engine(engine):
    """Set the bot engine reference for control endpoints."""
    global _bot_engine
    _bot_engine = engine


# ─── Portfolio ────────────────────────────────────────────────


@router.get("/portfolio", response_model=PortfolioResponse)
async def get_portfolio():
    """Get current portfolio snapshot with balances and PnL."""
    return PortfolioResponse(**bot_state.get_portfolio_dict())


# ─── Trade History ────────────────────────────────────────────


@router.get("/trades", response_model=List[TradeResponse])
async def get_trades(limit: int = 5, db: AsyncSession = Depends(get_db)):
    """Get last N completed trades from the database."""
    stmt = (
        select(Trade)
        .where(Trade.status == TradeStatus.CLOSED)
        .order_by(desc(Trade.exit_time))
        .limit(limit)
    )
    result = await db.execute(stmt)
    trades = result.scalars().all()
    return [TradeResponse.model_validate(t) for t in trades]


# ─── Running Trade ────────────────────────────────────────────


@router.get("/running")
async def get_running_trades():
    """Get currently active trades."""
    active = bot_state.get_active_trades_list()
    return {"trades": active}


# ─── Bot Status ───────────────────────────────────────────────


@router.get("/status", response_model=BotStatusResponse)
async def get_status():
    """Get current bot operational status."""
    status = bot_state.get_status_dict()
    return BotStatusResponse(**status)


# ─── Bot Controls ─────────────────────────────────────────────


@router.post("/bot/start", response_model=BotActionResponse)
async def start_bot():
    """Start the trading bot."""
    if _bot_engine is None:
        return BotActionResponse(
            success=False, message="Bot engine not initialized", new_status="error"
        )

    if bot_state.status == BotStatus.RUNNING:
        return BotActionResponse(
            success=False, message="Bot is already running", new_status="running"
        )

    await _bot_engine.start()
    return BotActionResponse(
        success=True, message="Bot started successfully", new_status="running"
    )


@router.post("/bot/pause", response_model=BotActionResponse)
async def pause_bot():
    """Pause the trading bot."""
    if _bot_engine is None:
        return BotActionResponse(
            success=False, message="Bot engine not initialized", new_status="error"
        )

    if bot_state.status != BotStatus.RUNNING:
        return BotActionResponse(
            success=False, message="Bot is not running", new_status=bot_state.status.value
        )

    await _bot_engine.pause()
    return BotActionResponse(
        success=True, message="Bot paused", new_status="paused"
    )


@router.post("/bot/resume", response_model=BotActionResponse)
async def resume_bot():
    """Resume the paused trading bot."""
    if _bot_engine is None:
        return BotActionResponse(
            success=False, message="Bot engine not initialized", new_status="error"
        )

    if bot_state.status != BotStatus.PAUSED:
        return BotActionResponse(
            success=False, message="Bot is not paused", new_status=bot_state.status.value
        )

    await _bot_engine.resume()
    return BotActionResponse(
        success=True, message="Bot resumed", new_status="running"
    )


@router.post("/bot/emergency-close", response_model=BotActionResponse)
async def emergency_close():
    """Emergency close all positions on both exchanges."""
    if _bot_engine is None:
        return BotActionResponse(
            success=False, message="Bot engine not initialized", new_status="error"
        )

    success, msg = await _bot_engine.emergency_close()
    return BotActionResponse(
        success=success,
        message=msg,
        new_status=bot_state.status.value,
    )


@router.post("/bot/stop", response_model=BotActionResponse)
async def stop_bot():
    """Stop the trading bot completely."""
    if _bot_engine is None:
        return BotActionResponse(
            success=False, message="Bot engine not initialized", new_status="error"
        )

    await _bot_engine.stop()
    return BotActionResponse(
        success=True, message="Bot stopped", new_status="stopped"
    )


# ─── WebSocket ────────────────────────────────────────────────


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time dashboard updates.
    Sends portfolio, running trade, and trade history data.
    """
    await websocket.accept()
    queue = bot_state.subscribe_ws()
    logger.info("WebSocket client connected")

    try:
        # Send initial state
        await websocket.send_json({
            "type": "portfolio",
            "data": bot_state.get_portfolio_dict(),
        })
        await websocket.send_json({
            "type": "status",
            "data": bot_state.get_status_dict(),
        })
        await websocket.send_json({
            "type": "trades",
            "data": {"trades": bot_state.get_last_trades(5)},
        })
        active = bot_state.get_active_trades_list()
        if active:
            await websocket.send_json({
                "type": "running_trade",
                "data": active[0],
            })

        # Stream updates from the queue
        while True:
            try:
                message = await asyncio.wait_for(queue.get(), timeout=30)
                await websocket.send_json(message)
            except asyncio.TimeoutError:
                # Send keepalive
                await websocket.send_json({"type": "ping"})
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        bot_state.unsubscribe_ws(queue)
