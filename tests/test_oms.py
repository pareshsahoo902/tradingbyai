import pytest
from src.oms.engine import OMSEngine
from src.risk.manager import RiskManager
from src.db.models import OrderSide
from unittest.mock import Mock, AsyncMock

@pytest.mark.asyncio
async def test_oms_engine_process_signal():
    risk_manager = RiskManager()
    risk_manager.max_capital_per_trade = 1000
    risk_manager.check_trade_allowed = Mock(return_value=True)

    paper_engine = AsyncMock()
    paper_engine.execute_order = AsyncMock()

    oms = OMSEngine(risk_manager, paper_engine)
    session = AsyncMock()

    signal = {"symbol": "TEST", "side": OrderSide.BUY, "price": 100}

    order = await oms.process_signal(signal, session)

    assert order is not None
    assert order.symbol == "TEST"
    assert order.side == OrderSide.BUY
    assert order.quantity == 10  # 1000 / 100
    assert order.price == 100

    # Verify execution routing was called
    paper_engine.execute_order.assert_called_once_with(order, session)