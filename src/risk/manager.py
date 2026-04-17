import logging
from src.config import config
from src.db.models import OrderSide

logger = logging.getLogger(__name__)

class RiskManager:
    def __init__(self):
        self.max_daily_loss = config.trading.max_daily_loss
        self.max_capital_per_trade = config.trading.capital * config.trading.max_capital_per_trade_pct
        self.total_capital = config.trading.capital
        self.daily_pnl = 0.0

    def set_daily_pnl(self, pnl: float):
        self.daily_pnl = pnl

    def check_trade_allowed(self, symbol: str, side: OrderSide, quantity: float, price: float) -> bool:
        # Check max daily loss
        if self.daily_pnl <= -self.max_daily_loss:
            logger.warning(f"Risk Check Failed: Max daily loss limit reached ({self.daily_pnl} <= {-self.max_daily_loss})")
            return False

        trade_value = quantity * price

        # Check max capital per trade
        if trade_value > self.max_capital_per_trade:
            logger.warning(f"Risk Check Failed: Trade value {trade_value} exceeds max capital per trade {self.max_capital_per_trade}")
            return False

        return True

    def calculate_position_size(self, price: float) -> float:
        """
        Calculate allowed quantity based on max capital per trade.
        """
        if price <= 0:
            return 0.0
        return int(self.max_capital_per_trade / price)