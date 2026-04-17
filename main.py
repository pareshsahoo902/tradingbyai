import asyncio
import logging
from src.config import config
from src.db.database import init_db, AsyncSessionLocal
from src.market_data.websocket import MarketDataWS
from src.market_data.aggregator import Aggregator
from src.risk.manager import RiskManager
from src.paper_trading.simulator import PaperTradingEngine
from src.oms.engine import OMSEngine
from src.strategies.orb import ORBStrategy
from src.strategies.ema import EMAStrategy

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting Paper Trading Simulator")

    # Initialize DB
    await init_db()

    # Initialize Components
    risk_manager = RiskManager()
    paper_engine = PaperTradingEngine()
    oms_engine = OMSEngine(risk_manager, paper_engine)

    # Initialize Strategies
    strategies = []
    if config.strategies.get("orb", {}).get("enabled", False):
        strategies.append(ORBStrategy(config.strategies["orb"]))
    if config.strategies.get("ema", {}).get("enabled", False):
        strategies.append(EMAStrategy(config.strategies["ema"]))

    logger.info(f"Loaded {len(strategies)} strategies")

    # Define Candle Callback
    async def on_candle(symbol: str, candle: dict):
        logger.debug(f"New candle for {symbol}: {candle}")
        async with AsyncSessionLocal() as session:
            for strategy in strategies:
                signal = await strategy.on_candle(symbol, candle)
                if signal:
                    logger.info(f"Signal generated: {signal}")
                    await oms_engine.process_signal(signal, session)

    # Initialize Aggregator with Candle Callback
    aggregator = Aggregator(on_candle)

    # Define Tick Callback
    async def on_tick(tick: dict):
        await aggregator.process_tick(tick)

    # Initialize and Connect Market Data WS
    ws_client = MarketDataWS(on_tick)

    # In a real scenario, this would connect to the actual broker WS.
    # For simulation, we wait until interrupted.
    try:
        # To test, we can mock a connection or let it run
        # await ws_client.connect()
        logger.info("System initialized and ready. (WebSocket connection commented out for dry run)")

        # Mock ticks for demonstration purposes (Removed per constraint: Do NOT use mock random data.
        # But to have a runable script we just sleep. The real system will call ws_client.connect()
        while True:
            await asyncio.sleep(1)

    except asyncio.CancelledError:
        logger.info("Shutting down...")
    finally:
        await ws_client.disconnect()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass