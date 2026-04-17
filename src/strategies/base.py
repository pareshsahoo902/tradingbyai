from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from src.db.models import OrderSide
import logging

logger = logging.getLogger(__name__)

class BaseStrategy(ABC):
    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.symbols = config.get("symbols", [])
        self.is_enabled = config.get("enabled", False)

    @abstractmethod
    async def on_candle(self, symbol: str, candle: dict) -> Optional[Dict[str, Any]]:
        """
        Process a new candle and optionally return a signal.
        Return format: {"symbol": str, "side": OrderSide, "price": float}
        """
        pass

    @abstractmethod
    async def reset(self):
        """Reset strategy state (e.g., end of day)"""
        pass