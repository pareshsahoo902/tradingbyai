import asyncio
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Dict, Any
from src.db.database import get_db, init_db
from src.db.models import Position, Order, Trade
from src.config import config
import logging

logger = logging.getLogger(__name__)

app = FastAPI(title="Paper Trading API")

# Global state to hold engine references
trading_state = {
    "is_running": False,
    "main_task": None
}

@app.on_event("startup")
async def startup_event():
    await init_db()
    logger.info("Database initialized.")

@app.get("/status")
async def get_status():
    return {"is_running": trading_state["is_running"]}

@app.post("/start")
async def start_trading():
    if trading_state["is_running"]:
        raise HTTPException(status_code=400, detail="Trading is already running")

    # In a real app, we'd trigger the main bot run loop here or start a background task
    trading_state["is_running"] = True
    return {"message": "Trading started"}

@app.post("/stop")
async def stop_trading():
    if not trading_state["is_running"]:
        raise HTTPException(status_code=400, detail="Trading is not running")

    trading_state["is_running"] = False
    # logic to gracefully stop the main loop
    return {"message": "Trading stopped"}

@app.get("/positions")
async def get_positions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Position))
    positions = result.scalars().all()
    return positions

@app.get("/pnl")
async def get_pnl(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Position))
    positions = result.scalars().all()
    total_realized = sum(p.realized_pnl for p in positions)
    return {
        "total_realized_pnl": total_realized,
        "positions_count": len(positions)
    }

@app.get("/config")
async def get_config():
    return {
        "broker": config.broker.dict(),
        "trading": config.trading.dict(),
        "strategies": config.strategies
    }