# Paper Trading Simulator

A production-grade paper trading simulator for intraday algorithmic trading using a broker API (Fyers / Samco / ICICI Breeze). The system mimics real trading behavior as closely as possible.

## 🎯 Objective
Build a modular, scalable Python-based system that:
- Consumes live market data via WebSocket
- Runs trading strategies (starting with ORB and EMA crossover)
- Simulates order execution (paper trading)
- Tracks PnL, positions, and risk
- Can later switch to real trading with minimal changes

---

## 🧩 System Architecture

Design the system with the following components:

1. Market Data Layer
   - Connect to broker WebSocket
   - Handle tick-level and candle aggregation (1-min candles)
   - Publish data to internal bus (Redis / in-memory queue)

2. Strategy Engine
   - Plug-and-play strategy architecture
   - Implement:
     - Opening Range Breakout (ORB)
     - EMA crossover with RSI filter
   - Strategy should emit signals: BUY / SELL / HOLD

3. Order Management System (OMS)
   - Accept signals from strategy
   - Validate orders
   - Send to:
     - Paper trading engine (for now)
     - Real broker API (future toggle)

4. Paper Trading Engine (CORE)
   - Simulate:
     - Market orders
     - Limit orders
   - Include:
     - Slippage (configurable)
     - Brokerage charges
     - Partial fills (optional advanced)
   - Maintain:
     - Positions
     - Trade history
     - Real-time PnL

5. Risk Management Layer
   - Max capital per trade
   - Max daily loss
   - Stop-loss / target enforcement

6. Storage Layer
   - PostgreSQL:
     - trades
     - orders
     - positions
   - Redis:
     - live ticks / signals

7. API Layer (FastAPI)
   - Endpoints:
     - Start/Stop trading
     - Get positions
     - Get PnL
     - Strategy config

8. Config System
   - YAML/JSON-based configs for:
     - strategy params
     - risk rules
     - broker selection

---

## ⚙️ Technical Requirements

- Language: Python
- Use async (asyncio, websockets)
- Clean architecture (separation of concerns)
- Logging (structured logs)
- Docker support
- .env config support

---

## 📊 Strategy Details

### 1. Opening Range Breakout (ORB)
- Capture first 15-min high/low
- BUY when price breaks high
- SELL when price breaks low
- SL = opposite range
- Target = 1.5x range

### 2. EMA Strategy
- EMA(9) and EMA(21)
- RSI(14)
- BUY when:
  - EMA9 > EMA21
  - RSI > 60
- SELL when:
  - EMA9 < EMA21
  - RSI < 40

---

## 💰 Simulation Rules

- Brokerage:
  - ₹20 per order
- Slippage:
  - 0.05% default
- Capital:
  - Configurable (e.g., ₹10,000)
- Position sizing:
  - Fixed % of capital

---

## 🔁 Execution Flow

WebSocket Tick → Candle Builder → Strategy → Signal → OMS → Paper Engine → DB
