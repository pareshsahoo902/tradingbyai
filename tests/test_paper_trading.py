import pytest
from unittest.mock import Mock, AsyncMock
from src.paper_trading.simulator import PaperTradingEngine
from src.db.models import Order, OrderSide, Trade, Position
from sqlalchemy.ext.asyncio import AsyncSession

class MockSession:
    def __init__(self):
        self.added = []
    def add(self, obj):
        self.added.append(obj)
    async def commit(self):
        pass
    async def flush(self):
        pass
    async def execute(self, stmt):
        mock_result = Mock()
        # Ensure it returns empty for new position
        mock_result.scalars().first.return_value = None
        return mock_result

@pytest.mark.asyncio
async def test_paper_trading_engine_execution():
    engine = PaperTradingEngine()
    engine.slippage_pct = 0.01  # 1% slippage
    engine.brokerage_per_order = 20

    order = Order(id=1, symbol="TEST", side=OrderSide.BUY, quantity=10, price=100)
    session = MockSession()

    await engine.execute_order(order, session)

    trades = [obj for obj in session.added if isinstance(obj, Trade)]
    assert len(trades) == 1
    trade = trades[0]

    assert trade.symbol == "TEST"
    assert trade.side == OrderSide.BUY
    assert trade.quantity == 10
    # Price + 1% slippage = 100 + 1 = 101
    assert trade.price == 101
    assert trade.brokerage == 20
    assert trade.slippage == 1