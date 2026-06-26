"""
FastAPI Application Entry Point.
Initializes the app, database, routes, and bot engine.
"""
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.bot.engine import BotEngine
from app.api.routes import router, set_bot_engine
from app.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# Bot engine instance
bot_engine: BotEngine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - startup and shutdown."""
    global bot_engine

    # Startup
    logger.info("Initializing database...")
    await init_db()

    logger.info("Creating bot engine...")
    bot_engine = BotEngine()
    set_bot_engine(bot_engine)

    logger.info("Application ready - use the dashboard to start the bot")

    yield

    # Shutdown
    logger.info("Shutting down...")
    if bot_engine:
        await bot_engine.cleanup()
    logger.info("Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="Crypto Arbitrage Bot",
    description="Automated funding arbitrage between Delta Exchange and CoinSwitch",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for React dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(router)


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the dashboard UI."""
    html_path = Path(__file__).parent / "static" / "index.html"
    return html_path.read_text()


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "bot_status": bot_engine is not None,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True,
    )
