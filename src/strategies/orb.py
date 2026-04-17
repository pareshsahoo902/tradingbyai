from typing import Dict, Any, Optional
from datetime import datetime
from src.strategies.base import BaseStrategy
from src.db.models import OrderSide
import logging

logger = logging.getLogger(__name__)

class ORBStrategy(BaseStrategy):
    def __init__(self, config: Dict[str, Any]):
        super().__init__("ORB", config)
        self.range_duration = self.config.get("range_duration_minutes", 15)
        self.ranges: Dict[str, Dict[str, float]] = {}
        self.traded_today: Dict[str, bool] = {sym: False for sym in self.symbols}
        self.candle_counts: Dict[str, int] = {sym: 0 for sym in self.symbols}

    async def on_candle(self, symbol: str, candle: dict) -> Optional[Dict[str, Any]]:
        if not self.is_enabled or symbol not in self.symbols:
            return None

        if self.traded_today.get(symbol, False):
            return None

        if symbol not in self.ranges:
            self.ranges[symbol] = {"high": -float('inf'), "low": float('inf')}

        self.candle_counts[symbol] = self.candle_counts.get(symbol, 0) + 1

        # Still forming the range
        if self.candle_counts[symbol] <= self.range_duration:
            self.ranges[symbol]["high"] = max(self.ranges[symbol]["high"], candle["high"])
            self.ranges[symbol]["low"] = min(self.ranges[symbol]["low"], candle["low"])
            logger.debug(f"ORB range forming for {symbol}: {self.ranges[symbol]}")
            return None

        # Range formed, look for breakout
        orb_high = self.ranges[symbol]["high"]
        orb_low = self.ranges[symbol]["low"]
        close = candle["close"]

        signal = None
        if close > orb_high:
            logger.info(f"ORB Buy Signal for {symbol}. Close: {close} > High: {orb_high}")
            signal = {"symbol": symbol, "side": OrderSide.BUY, "price": close}
            self.traded_today[symbol] = True
        elif close < orb_low:
            logger.info(f"ORB Sell Signal for {symbol}. Close: {close} < Low: {orb_low}")
            signal = {"symbol": symbol, "side": OrderSide.SELL, "price": close}
            self.traded_today[symbol] = True

        return signal

    async def reset(self):
        self.ranges.clear()
        self.candle_counts = {sym: 0 for sym in self.symbols}
        self.traded_today = {sym: False for sym in self.symbols}
        logger.info("ORB Strategy state reset")