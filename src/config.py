import yaml
from pydantic_settings import BaseSettings
from pydantic import BaseModel
from typing import List, Dict, Any

class BrokerConfig(BaseModel):
    name: str
    websocket_url: str

class TradingConfig(BaseModel):
    capital: float
    max_daily_loss: float
    max_capital_per_trade_pct: float
    slippage_pct: float
    brokerage_per_order: float

class AppSettings(BaseSettings):
    database_url: str = "postgresql+asyncpg://user:password@localhost/trading"
    redis_url: str = "redis://localhost:6379/0"

class Config:
    def __init__(self, config_file: str = "config.yaml"):
        with open(config_file, "r") as f:
            self._config = yaml.safe_load(f)

        self.broker = BrokerConfig(**self._config.get("broker", {}))
        self.trading = TradingConfig(**self._config.get("trading", {}))
        self.strategies = self._config.get("strategies", {})
        self.settings = AppSettings()

# Global config instance
config = Config()