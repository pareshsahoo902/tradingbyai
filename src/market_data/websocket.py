import asyncio
import json
import logging
from typing import Callable, Awaitable
import websockets
from src.config import config

logger = logging.getLogger(__name__)

class MarketDataWS:
    def __init__(self, callback: Callable[[dict], Awaitable[None]]):
        self.url = config.broker.websocket_url
        self.callback = callback
        self.connected = False
        self._ws = None

    async def connect(self):
        while True:
            try:
                logger.info(f"Connecting to market data WS: {self.url}")
                async with websockets.connect(self.url) as ws:
                    self._ws = ws
                    self.connected = True
                    logger.info("Connected to market data WS")
                    await self._listen()
            except Exception as e:
                self.connected = False
                logger.error(f"WebSocket connection error: {e}. Reconnecting in 5s...")
                await asyncio.sleep(5)

    async def _listen(self):
        try:
            async for message in self._ws:
                try:
                    data = json.loads(message)
                    # Expected tick format: {"symbol": "NSE:NIFTY50-EQ", "price": 22000.5, "timestamp": 1713330000}
                    await self.callback(data)
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse WS message: {message}")
        except websockets.exceptions.ConnectionClosed:
            logger.warning("WebSocket connection closed")
            self.connected = False

    async def disconnect(self):
        if self._ws and not self._ws.closed:
            await self._ws.close()
            self.connected = False
            logger.info("Disconnected from market data WS")