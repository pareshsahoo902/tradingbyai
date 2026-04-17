import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from src.db.models import Order, Trade, Position, OrderStatus, OrderSide
from src.config import config

logger = logging.getLogger(__name__)

class PaperTradingEngine:
    def __init__(self):
        self.slippage_pct = config.trading.slippage_pct
        self.brokerage_per_order = config.trading.brokerage_per_order

    async def execute_order(self, order: Order, session: AsyncSession):
        """
        Simulate order execution with slippage and brokerage.
        """
        # Calculate execution price with slippage
        slippage_amount = order.price * self.slippage_pct
        if order.side == OrderSide.BUY:
            exec_price = order.price + slippage_amount
        else:
            exec_price = order.price - slippage_amount

        # Create Trade record
        trade = Trade(
            order_id=order.id,
            symbol=order.symbol,
            side=order.side,
            quantity=order.quantity,
            price=exec_price,
            brokerage=self.brokerage_per_order,
            slippage=slippage_amount
        )
        session.add(trade)

        # Update Order status
        order.status = OrderStatus.FILLED
        session.add(order)

        # Update Position
        await self._update_position(session, trade)

        await session.commit()
        logger.info(f"Paper Engine: Executed Order {order.id} at {exec_price}")

    async def _update_position(self, session: AsyncSession, trade: Trade):
        result = await session.execute(select(Position).where(Position.symbol == trade.symbol))
        position = result.scalars().first()

        if not position:
            position = Position(
                symbol=trade.symbol,
                quantity=0.0,
                average_price=0.0,
                realized_pnl=0.0
            )
            session.add(position)
            await session.flush() # ensure ID is generated

        trade_qty = trade.quantity if trade.side == OrderSide.BUY else -trade.quantity

        # If position is being opened or added to
        if position.quantity == 0 or (position.quantity > 0 and trade_qty > 0) or (position.quantity < 0 and trade_qty < 0):
            # Recalculate average price
            total_value = (abs(position.quantity) * position.average_price) + (abs(trade_qty) * trade.price)
            new_qty = abs(position.quantity) + abs(trade_qty)
            position.average_price = total_value / new_qty
            position.quantity += trade_qty
        else:
            # Position is being reduced or reversed
            # Calculate realized PnL
            qty_closed = min(abs(position.quantity), abs(trade_qty))
            if position.quantity > 0: # Long position closed
                pnl = (trade.price - position.average_price) * qty_closed
            else: # Short position closed
                pnl = (position.average_price - trade.price) * qty_closed

            position.realized_pnl += pnl - trade.brokerage # Subtract brokerage

            # Update quantity
            position.quantity += trade_qty

            # If reversed, average price becomes the new trade price
            if (position.quantity > 0 and trade_qty > 0) or (position.quantity < 0 and trade_qty < 0):
                position.average_price = trade.price
            elif position.quantity == 0:
                position.average_price = 0.0

        session.add(position)