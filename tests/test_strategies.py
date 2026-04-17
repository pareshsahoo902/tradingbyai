import pytest
from src.strategies.orb import ORBStrategy
from src.db.models import OrderSide

@pytest.mark.asyncio
async def test_orb_strategy():
    config = {
        "enabled": True,
        "symbols": ["TEST"],
        "range_duration_minutes": 2
    }
    strategy = ORBStrategy(config)

    # 1st minute candle
    await strategy.on_candle("TEST", {"close": 100, "high": 105, "low": 95})
    # 2nd minute candle
    await strategy.on_candle("TEST", {"close": 102, "high": 106, "low": 98})

    # Check range formed
    assert strategy.ranges["TEST"]["high"] == 106
    assert strategy.ranges["TEST"]["low"] == 95

    # 3rd minute candle - Breakout High
    signal = await strategy.on_candle("TEST", {"close": 107, "high": 108, "low": 101})

    assert signal is not None
    assert signal["symbol"] == "TEST"
    assert signal["side"] == OrderSide.BUY
    assert signal["price"] == 107