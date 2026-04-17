from typing import Dict, Any, Optional
import pandas as pd
import ta
from src.strategies.base import BaseStrategy
from src.db.models import OrderSide
import logging

logger = logging.getLogger(__name__)

class EMAStrategy(BaseStrategy):
    def __init__(self, config: Dict[str, Any]):
        super().__init__("EMA_RSI", config)
        self.fast_ema_period = self.config.get("fast_ema", 9)
        self.slow_ema_period = self.config.get("slow_ema", 21)
        self.rsi_period = self.config.get("rsi_period", 14)
        self.rsi_buy_threshold = self.config.get("rsi_buy_threshold", 60)
        self.rsi_sell_threshold = self.config.get("rsi_sell_threshold", 40)

        # Keep track of history per symbol
        self.history: Dict[str, pd.DataFrame] = {sym: pd.DataFrame(columns=["close"]) for sym in self.symbols}
        self.current_positions: Dict[str, Optional[OrderSide]] = {sym: None for sym in self.symbols}

    async def on_candle(self, symbol: str, candle: dict) -> Optional[Dict[str, Any]]:
        if not self.is_enabled or symbol not in self.symbols:
            return None

        # Append new close price
        df = self.history[symbol]
        new_row = pd.DataFrame({"close": [candle["close"]]})

        # We use pd.concat to add the new row
        self.history[symbol] = pd.concat([df, new_row], ignore_index=True)

        # Optimization: keep only necessary rows
        max_period = max(self.fast_ema_period, self.slow_ema_period, self.rsi_period)
        if len(self.history[symbol]) > max_period * 2:
            self.history[symbol] = self.history[symbol].tail(max_period * 2).reset_index(drop=True)

        df = self.history[symbol]

        # Need enough data to compute indicators
        if len(df) < max_period:
            return None

        # Calculate Indicators
        fast_ema = ta.trend.EMAIndicator(close=df["close"], window=self.fast_ema_period).ema_indicator().iloc[-1]
        slow_ema = ta.trend.EMAIndicator(close=df["close"], window=self.slow_ema_period).ema_indicator().iloc[-1]
        rsi = ta.momentum.RSIIndicator(close=df["close"], window=self.rsi_period).rsi().iloc[-1]

        signal = None
        current_pos = self.current_positions[symbol]

        if fast_ema > slow_ema and rsi > self.rsi_buy_threshold:
            if current_pos != OrderSide.BUY:
                logger.info(f"EMA Buy Signal for {symbol}")
                signal = {"symbol": symbol, "side": OrderSide.BUY, "price": candle["close"]}
                self.current_positions[symbol] = OrderSide.BUY

        elif fast_ema < slow_ema and rsi < self.rsi_sell_threshold:
            if current_pos != OrderSide.SELL:
                logger.info(f"EMA Sell Signal for {symbol}")
                signal = {"symbol": symbol, "side": OrderSide.SELL, "price": candle["close"]}
                self.current_positions[symbol] = OrderSide.SELL

        return signal

    async def reset(self):
        self.history = {sym: pd.DataFrame(columns=["close"]) for sym in self.symbols}
        self.current_positions = {sym: None for sym in self.symbols}
        logger.info("EMA Strategy state reset")