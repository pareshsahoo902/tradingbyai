import logging
from typing import Dict, Any, List
from src.db.models import Order, OrderSide, OrderType, OrderStatus
from src.risk.manager import RiskManager
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

class OMSEngine:
    def __init__(self, risk_manager: RiskManager, paper_engine: Any):
        self.risk_manager = risk_manager
        self.paper_engine = paper_engine

    async def process_signal(self, signal: Dict[str, Any], session: AsyncSession) -> Order:
        """
        Processes a strategy signal, runs risk checks, and routes to execution engine.
        """
        symbol = signal["symbol"]
        side = signal["side"]
        price = signal["price"]

        # Calculate quantity based on risk rules
        quantity = self.risk_manager.calculate_position_size(price)

        if quantity <= 0:
            logger.warning(f"OMS: Calculated quantity is zero for {symbol} at {price}")
            return None

        # Run risk check
        if not self.risk_manager.check_trade_allowed(symbol, side, quantity, price):
            logger.warning(f"OMS: Risk check failed for {side.name} {quantity} {symbol}")
            return None

        # Create Order record
        order = Order(
            symbol=symbol,
            side=side,
            type=OrderType.MARKET, # Simplified to Market for now
            quantity=quantity,
            price=price,
            status=OrderStatus.PENDING
        )

        session.add(order)
        await session.commit()
        await session.refresh(order)

        logger.info(f"OMS: Created Order {order.id} - {side.name} {quantity} {symbol}")

        # Route to execution engine
        await self.paper_engine.execute_order(order, session)

        return order