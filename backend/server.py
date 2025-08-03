from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import asyncio
import json
from datetime import datetime

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import uuid
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from ta import add_all_ta_features
from ta.momentum import RSIIndicator
from ta.trend import MACD
from ta.volume import ChaikinMoneyFlowIndicator
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Trading configuration
MT5_LOGIN = os.environ.get('MT5_LOGIN', 'ISFtrader')
MT5_PASSWORD = os.environ.get('MT5_PASSWORD', 'bLb9EnNU')
MAX_RISK_PER_TRADE = float(os.environ.get('MAX_RISK_PER_TRADE', 0.05))
DAILY_LOSS_LIMIT = float(os.environ.get('DAILY_LOSS_LIMIT', 0.05))
MAX_POSITIONS = int(os.environ.get('MAX_POSITIONS', 3))
TRADING_PAIRS = ["USDJPY", "EURUSD", "GBPUSD"]

# Create the main app
app = FastAPI(title="Intraday Trading Robot", version="1.0.0")
api_router = APIRouter(prefix="/api")

# WebSocket manager for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

# Pydantic Models
class AccountInfo(BaseModel):
    login: str
    balance: float
    equity: float
    margin: float
    free_margin: float
    margin_level: float
    profit: float
    currency: str
    server: str
    company: str

class MarketData(BaseModel):
    symbol: str
    bid: float
    ask: float
    spread: float
    timestamp: datetime
    volume: float

class TechnicalIndicators(BaseModel):
    symbol: str
    rsi: float
    macd: float
    macd_signal: float
    macd_histogram: float
    chaikin_oscillator: float
    timestamp: datetime

class TradeSignal(BaseModel):
    symbol: str
    signal: str  # BUY, SELL, HOLD
    strength: float  # 0-1
    rsi_value: float
    macd_value: float
    chaikin_value: float
    timestamp: datetime

class Position(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    symbol: str
    type: str  # BUY or SELL
    volume: float
    open_price: float
    current_price: float
    profit: float
    open_time: datetime
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None

class Trade(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    symbol: str
    type: str
    volume: float
    open_price: float
    close_price: Optional[float] = None
    profit: Optional[float] = None
    open_time: datetime
    close_time: Optional[datetime] = None
    status: str  # OPEN, CLOSED, CANCELLED

class RiskMetrics(BaseModel):
    daily_pnl: float
    daily_pnl_percentage: float
    total_positions: int
    risk_per_trade: float
    remaining_daily_risk: float
    can_trade: bool

# Mock MT5 Trading Engine
class MockTradingEngine:
    def __init__(self):
        self.account_balance = 10000.0
        self.positions: List[Position] = []
        self.daily_pnl = 0.0
        self.last_reset = datetime.now().date()
        self.market_data = {}
        self.is_connected = False
        
    async def connect(self):
        """Mock MT5 connection"""
        self.is_connected = True
        logging.info(f"Connected to MT5 Demo Account: {MT5_LOGIN}")
        return True
    
    def reset_daily_pnl_if_needed(self):
        """Reset daily P&L if it's a new day"""
        if datetime.now().date() > self.last_reset:
            self.daily_pnl = 0.0
            self.last_reset = datetime.now().date()
    
    def get_account_info(self) -> AccountInfo:
        """Get account information"""
        equity = self.account_balance + sum([p.profit for p in self.positions])
        return AccountInfo(
            login=MT5_LOGIN,
            balance=self.account_balance,
            equity=equity,
            margin=sum([p.volume * 1000 for p in self.positions]) * 0.01,
            free_margin=equity - sum([p.volume * 1000 for p in self.positions]) * 0.01,
            margin_level=100.0 if len(self.positions) == 0 else (equity / (sum([p.volume * 1000 for p in self.positions]) * 0.01)) * 100,
            profit=sum([p.profit for p in self.positions]),
            currency="USD",
            server="Demo",
            company="MetaQuotes"
        )
    
    def get_market_data(self, symbol: str) -> MarketData:
        """Get current market data for symbol"""
        # Mock market data with realistic forex prices
        base_prices = {
            "USDJPY": 150.25,
            "EURUSD": 1.0875,
            "GBPUSD": 1.2650
        }
        
        base_price = base_prices.get(symbol, 1.0000)
        # Add some random variation (±0.1%)
        variation = random.uniform(-0.001, 0.001)
        current_price = base_price * (1 + variation)
        
        spread = 0.0002 if "USD" in symbol else 0.0001
        
        market_data = MarketData(
            symbol=symbol,
            bid=current_price,
            ask=current_price + spread,
            spread=spread,
            timestamp=datetime.now(),
            volume=random.uniform(1000, 5000)
        )
        
        self.market_data[symbol] = market_data
        return market_data
    
    def calculate_technical_indicators(self, symbol: str) -> TechnicalIndicators:
        """Calculate RSI, MACD, and Chaikin Oscillator"""
        # Generate mock historical data for calculations
        dates = pd.date_range(end=datetime.now(), periods=100, freq='5min')
        base_price = 150.25 if symbol == "USDJPY" else 1.0875 if symbol == "EURUSD" else 1.2650
        
        # Generate realistic price data
        price_changes = np.random.normal(0, 0.001, 100)
        prices = [base_price]
        for change in price_changes[1:]:
            prices.append(prices[-1] * (1 + change))
        
        df = pd.DataFrame({
            'close': prices,
            'high': [p * (1 + abs(np.random.normal(0, 0.0005))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.0005))) for p in prices],
            'volume': np.random.uniform(1000, 5000, 100)
        })
        
        # Calculate indicators
        rsi_indicator = RSIIndicator(close=df['close'], window=14)
        macd_indicator = MACD(close=df['close'])
        chaikin_indicator = ChaikinMoneyFlowIndicator(
            high=df['high'], low=df['low'], close=df['close'], volume=df['volume']
        )
        
        return TechnicalIndicators(
            symbol=symbol,
            rsi=rsi_indicator.rsi().iloc[-1],
            macd=macd_indicator.macd().iloc[-1],
            macd_signal=macd_indicator.macd_signal().iloc[-1],
            macd_histogram=macd_indicator.macd_diff().iloc[-1],
            chaikin_oscillator=chaikin_indicator.chaikin_money_flow().iloc[-1],
            timestamp=datetime.now()
        )
    
    def generate_trade_signal(self, indicators: TechnicalIndicators) -> TradeSignal:
        """Generate trading signal based on RSI + MACD + Chaikin strategy"""
        rsi = indicators.rsi
        macd_histogram = indicators.macd_histogram
        chaikin = indicators.chaikin_oscillator
        
        # Trading logic: RSI + MACD + Chaikin combined strategy
        buy_signals = 0
        sell_signals = 0
        
        # RSI signals (more sensitive for demo)
        if rsi < 40:  # More sensitive oversold
            buy_signals += 1
        elif rsi > 60:  # More sensitive overbought
            sell_signals += 1
        
        # MACD signals
        if macd_histogram > 0:  # MACD above signal line
            buy_signals += 1
        else:  # MACD below signal line
            sell_signals += 1
        
        # Chaikin Oscillator signals
        if chaikin > 0:  # Positive money flow
            buy_signals += 1
        else:  # Negative money flow
            sell_signals += 1
        
        # Determine signal (more aggressive for demo)
        if buy_signals >= 2:
            signal = "BUY"
            strength = buy_signals / 3.0
        elif sell_signals >= 2:
            signal = "SELL"
            strength = sell_signals / 3.0
        else:
            # For demo purposes, generate weak signals instead of HOLD
            if buy_signals > sell_signals:
                signal = "BUY"
                strength = 0.3
            elif sell_signals > buy_signals:
                signal = "SELL"
                strength = 0.3
            else:
                signal = "HOLD"
                strength = 0.5
        
        return TradeSignal(
            symbol=indicators.symbol,
            signal=signal,
            strength=strength,
            rsi_value=rsi,
            macd_value=macd_histogram,
            chaikin_value=chaikin,
            timestamp=datetime.now()
        )
    
    def can_open_position(self) -> tuple[bool, str]:
        """Check if we can open a new position based on risk management"""
        self.reset_daily_pnl_if_needed()
        
        # Check daily loss limit
        daily_loss_pct = abs(self.daily_pnl) / self.account_balance
        if self.daily_pnl < 0 and daily_loss_pct >= DAILY_LOSS_LIMIT:
            return False, f"Daily loss limit reached: {daily_loss_pct:.2%}"
        
        # Check maximum positions
        if len(self.positions) >= MAX_POSITIONS:
            return False, f"Maximum positions limit reached: {len(self.positions)}/{MAX_POSITIONS}"
        
        return True, "Can trade"
    
    def calculate_position_size(self, symbol: str, signal_strength: float) -> float:
        """Calculate position size based on risk management"""
        account_info = self.get_account_info()
        risk_amount = account_info.equity * MAX_RISK_PER_TRADE * signal_strength
        
        # For forex pairs, 1 lot = 100,000 units
        # Risk per pip varies by pair
        pip_values = {
            "USDJPY": 0.01,
            "EURUSD": 10.0,
            "GBPUSD": 10.0
        }
        
        pip_value = pip_values.get(symbol, 10.0)
        stop_loss_pips = 20  # 20 pip stop loss
        
        # Calculate lot size: Risk Amount / (Stop Loss in Pips * Pip Value)
        lot_size = risk_amount / (stop_loss_pips * pip_value)
        
        # Minimum lot size is usually 0.01
        return max(0.01, min(lot_size, 1.0))  # Cap at 1 lot
    
    async def open_position(self, symbol: str, signal: TradeSignal) -> Optional[Position]:
        """Open a new position"""
        can_trade, reason = self.can_open_position()
        if not can_trade:
            logging.warning(f"Cannot open position: {reason}")
            return None
        
        market_data = self.get_market_data(symbol)
        volume = self.calculate_position_size(symbol, signal.strength)
        
        # Determine position type and price
        if signal.signal == "BUY":
            position_type = "BUY"
            open_price = market_data.ask
        else:
            position_type = "SELL"
            open_price = market_data.bid
        
        # Calculate stop loss and take profit
        if symbol == "USDJPY":
            stop_distance = 0.20  # 20 pips
            tp_distance = 0.40   # 40 pips (2:1 RR)
        else:
            stop_distance = 0.0020  # 20 pips
            tp_distance = 0.0040    # 40 pips
        
        if position_type == "BUY":
            stop_loss = open_price - stop_distance
            take_profit = open_price + tp_distance
        else:
            stop_loss = open_price + stop_distance
            take_profit = open_price - tp_distance
        
        position = Position(
            symbol=symbol,
            type=position_type,
            volume=volume,
            open_price=open_price,
            current_price=open_price,
            profit=0.0,
            open_time=datetime.now(),
            stop_loss=stop_loss,
            take_profit=take_profit
        )
        
        self.positions.append(position)
        
        # Save to database
        await db.trades.insert_one(position.dict())
        
        logging.info(f"Opened {position_type} position for {symbol}: {volume} lots at {open_price}")
        return position
    
    def update_positions(self):
        """Update all open positions with current prices and P&L"""
        for position in self.positions:
            market_data = self.get_market_data(position.symbol)
            
            if position.type == "BUY":
                position.current_price = market_data.bid
                position.profit = (position.current_price - position.open_price) * position.volume * 100000
            else:
                position.current_price = market_data.ask
                position.profit = (position.open_price - position.current_price) * position.volume * 100000
            
            # Check for stop loss or take profit
            should_close = False
            if position.type == "BUY":
                if position.current_price <= position.stop_loss or position.current_price >= position.take_profit:
                    should_close = True
            else:
                if position.current_price >= position.stop_loss or position.current_price <= position.take_profit:
                    should_close = True
            
            if should_close:
                asyncio.create_task(self.close_position(position.id))
    
    async def close_position(self, position_id: str) -> bool:
        """Close a position"""
        position = next((p for p in self.positions if p.id == position_id), None)
        if not position:
            return False
        
        # Update final profit
        self.account_balance += position.profit
        self.daily_pnl += position.profit
        
        # Remove from positions
        self.positions.remove(position)
        
        # Update database
        await db.trades.update_one(
            {"id": position_id},
            {"$set": {"status": "CLOSED", "close_time": datetime.now(), "profit": position.profit}}
        )
        
        logging.info(f"Closed position {position_id}: Profit ${position.profit:.2f}")
        return True
    
    def get_risk_metrics(self) -> RiskMetrics:
        """Get current risk metrics"""
        self.reset_daily_pnl_if_needed()
        account_info = self.get_account_info()
        
        daily_pnl_pct = (self.daily_pnl / self.account_balance) * 100
        remaining_daily_risk = max(0, DAILY_LOSS_LIMIT - abs(daily_pnl_pct) / 100)
        can_trade = len(self.positions) < MAX_POSITIONS and abs(daily_pnl_pct) / 100 < DAILY_LOSS_LIMIT
        
        return RiskMetrics(
            daily_pnl=self.daily_pnl,
            daily_pnl_percentage=daily_pnl_pct,
            total_positions=len(self.positions),
            risk_per_trade=MAX_RISK_PER_TRADE * 100,
            remaining_daily_risk=remaining_daily_risk * 100,
            can_trade=can_trade
        )

# Initialize trading engine
trading_engine = MockTradingEngine()

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Intraday Trading Robot API", "status": "active"}

@api_router.post("/connect")
async def connect_mt5():
    """Connect to MetaTrader 5"""
    success = await trading_engine.connect()
    return {"connected": success, "login": MT5_LOGIN}

@api_router.get("/account", response_model=AccountInfo)
async def get_account_info():
    """Get account information"""
    return trading_engine.get_account_info()

@api_router.get("/market/{symbol}", response_model=MarketData)
async def get_market_data(symbol: str):
    """Get market data for a symbol"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    return trading_engine.get_market_data(symbol)

@api_router.get("/indicators/{symbol}", response_model=TechnicalIndicators)
async def get_technical_indicators(symbol: str):
    """Get technical indicators for a symbol"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    return trading_engine.calculate_technical_indicators(symbol)

@api_router.get("/signal/{symbol}", response_model=TradeSignal)
async def get_trade_signal(symbol: str):
    """Get trading signal for a symbol"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    indicators = trading_engine.calculate_technical_indicators(symbol)
    return trading_engine.generate_trade_signal(indicators)

@api_router.get("/positions", response_model=List[Position])
async def get_positions():
    """Get all open positions"""
    trading_engine.update_positions()
    return trading_engine.positions

@api_router.get("/risk", response_model=RiskMetrics)
async def get_risk_metrics():
    """Get risk management metrics"""
    return trading_engine.get_risk_metrics()

@api_router.post("/trade/{symbol}")
async def execute_trade(symbol: str, force: bool = False):
    """Execute a trade based on current signals"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    
    indicators = trading_engine.calculate_technical_indicators(symbol)
    signal = trading_engine.generate_trade_signal(indicators)
    
    # For demonstration, allow forced trades on HOLD signals
    if signal.signal in ["BUY", "SELL"] or (force and signal.signal == "HOLD"):
        # If HOLD and forced, convert to BUY or SELL based on RSI
        if signal.signal == "HOLD" and force:
            if signal.rsi_value < 50:
                signal.signal = "BUY"
                signal.strength = 0.4
            else:
                signal.signal = "SELL"
                signal.strength = 0.4
        
        position = await trading_engine.open_position(symbol, signal)
        if position:
            await manager.broadcast(json.dumps({
                "type": "new_position",
                "data": position.dict()
            }, cls=DateTimeEncoder))
            return {"success": True, "position": position}
        else:
            return {"success": False, "message": "Risk management prevented trade"}
    else:
        return {"success": False, "message": "No trading signal"}

@api_router.post("/close/{position_id}")
async def close_position(position_id: str):
    """Close a specific position"""
    success = await trading_engine.close_position(position_id)
    if success:
        await manager.broadcast(json.dumps({
            "type": "position_closed",
            "position_id": position_id
        }, cls=DateTimeEncoder))
    return {"success": success}

@api_router.get("/auto-trade/status")
async def get_auto_trade_status():
    """Get auto-trading status"""
    return {"auto_trade_enabled": False, "message": "Auto-trading not implemented yet"}

# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Send real-time updates
            for symbol in TRADING_PAIRS:
                market_data = trading_engine.get_market_data(symbol)
                indicators = trading_engine.calculate_technical_indicators(symbol)
                signal = trading_engine.generate_trade_signal(indicators)
                
                await manager.send_personal_message(json.dumps({
                    "type": "market_update",
                    "symbol": symbol,
                    "market_data": market_data.dict(),
                    "indicators": indicators.dict(),
                    "signal": signal.dict()
                }, cls=DateTimeEncoder), websocket)
            
            # Update positions
            trading_engine.update_positions()
            
            # Send position updates
            await manager.send_personal_message(json.dumps({
                "type": "positions_update",
                "positions": [p.dict() for p in trading_engine.positions],
                "risk_metrics": trading_engine.get_risk_metrics().dict()
            }, cls=DateTimeEncoder), websocket)
            
            await asyncio.sleep(5)  # Update every 5 seconds
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    """Initialize trading engine on startup"""
    await trading_engine.connect()
    logger.info("Trading Robot initialized successfully")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()