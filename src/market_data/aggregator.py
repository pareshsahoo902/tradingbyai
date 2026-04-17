import asyncio
from datetime import datetime
from typing import Dict, Any, Callable, Awaitable
import logging

logger = logging.getLogger(__name__)

class Aggregator:
    def __init__(self, on_candle: Callable[[str, dict], Awaitable[None]]):
        self.on_candle = on_candle
        # Store incomplete candles: {symbol: {"open": X, "high": Y, "low": Z, "close": W, "volume": V, "start_time": T}}
        self.current_candles: Dict[str, dict] = {}
        # We aggregate 1-minute candles.
        self.interval_seconds = 60

    async def process_tick(self, tick: dict):
        symbol = tick.get("symbol")
        price = tick.get("price")
        timestamp = tick.get("timestamp")
        volume = tick.get("volume", 0)

        if not symbol or price is None or not timestamp:
            return

        # Calculate the candle start time for a 1-min interval
        candle_start = (timestamp // self.interval_seconds) * self.interval_seconds

        if symbol not in self.current_candles:
            self.current_candles[symbol] = self._create_new_candle(price, volume, candle_start)
            return

        current_candle = self.current_candles[symbol]

        if current_candle["start_time"] == candle_start:
            # Update existing candle
            current_candle["high"] = max(current_candle["high"], price)
            current_candle["low"] = min(current_candle["low"], price)
            current_candle["close"] = price
            current_candle["volume"] += volume
        else:
            # New minute started. Emit the old candle.
            finished_candle = current_candle.copy()
            finished_candle["timestamp"] = finished_candle["start_time"]
            await self.on_candle(symbol, finished_candle)

            # Start new candle
            self.current_candles[symbol] = self._create_new_candle(price, volume, candle_start)

    def _create_new_candle(self, price: float, volume: float, start_time: int) -> dict:
        return {
            "open": price,
            "high": price,
            "low": price,
            "close": price,
            "volume": volume,
            "start_time": start_time
        }