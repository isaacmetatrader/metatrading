from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import asyncio
import json
from datetime import datetime, timedelta
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import uuid
import pandas as pd
import numpy as np

# Import advanced trading engine and economic intelligence
from advanced_trading_engine import (
    AdvancedTradingEngine,
    AdvancedTechnicalIndicators,
    MarketConditions,
    AdvancedTradeSignal,
    PerformanceMetrics,
    TradingTimeManager
)

from economic_intelligence import (
    EconomicIntelligenceEngine,
    FundamentalAnalysis,
    EconomicEvent,
    MarketNews,
    CentralBankAction,
    economic_engine
)

from robot_config import (
    ConfigManager,
    RobotConfig,
    config_manager
)

from auto_trading_engine import (
    AutoTradingEngine,
    TradeProbability,
    AutoTradingStatus,
    auto_trading_engine
)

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
MAX_DRAWDOWN = float(os.environ.get('MAX_DRAWDOWN', 0.10))
# Extended Trading Pairs including Major Forex and Commodities
TRADING_PAIRS = [
    # Major Forex Pairs
    "EURUSD", "GBPUSD", "USDJPY", "USDCHF",
    # Other Popular Pairs  
    "AUDUSD", "USDCAD", "NZDUSD",
    # Cross Pairs
    "EURJPY", "GBPJPY", "EURGBP",
    # Commodities
    "XAUUSD",  # Gold
    "XAGUSD",  # Silver
    "USOIL",   # WTI Oil
    "UKOIL"    # Brent Oil
]

# Create the main app
app = FastAPI(title="Advanced Intraday Trading Robot", version="2.0.0")
api_router = APIRouter(prefix="/api")

# JSON encoder for datetime objects
class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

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

# Enhanced Pydantic Models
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
    
    # Advanced metrics
    total_return_percentage: float
    current_drawdown: float
    max_drawdown_reached: float

class MarketData(BaseModel):
    symbol: str
    bid: float
    ask: float
    spread: float
    timestamp: datetime
    volume: float
    
    # Enhanced market data
    price_change_24h: float
    price_change_percentage: float
    volatility_rank: str  # LOW, NORMAL, HIGH

class Position(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    symbol: str
    type: str  # BUY or SELL
    volume: float
    open_price: float
    current_price: float
    profit: float
    profit_percentage: float
    open_time: datetime
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    
    # Advanced position data
    trailing_stop_active: bool = False
    breakeven_moved: bool = False
    atr_at_entry: float = 0.0
    risk_reward_ratio: float = 0.0

class EnhancedRiskMetrics(BaseModel):
    daily_pnl: float
    daily_pnl_percentage: float
    total_positions: int
    risk_per_trade: float
    remaining_daily_risk: float
    can_trade: bool
    
    # Advanced risk metrics
    current_drawdown: float
    max_drawdown: float
    drawdown_status: str  # OK, WARNING, CRITICAL
    trading_session_active: bool
    news_restriction_active: bool
    volatility_condition: str
    overall_risk_score: int  # 1-10

class TradingStatus(BaseModel):
    system_status: str  # ACTIVE, PAUSED, STOPPED
    trading_allowed: bool
    session_active: bool
    news_pause: bool
    drawdown_limit_hit: bool
    daily_limit_hit: bool
    reason: str

# Initialize advanced trading engine and auto-trading
advanced_engine = AdvancedTradingEngine()
time_manager = TradingTimeManager()

# Initialize auto-trading engine
from auto_trading_engine import AutoTradingEngine
auto_engine = AutoTradingEngine(advanced_engine)

# API Routes
@api_router.get("/")
async def root():
    return {
        "message": "Advanced Intraday Trading Robot API", 
        "status": "active",
        "version": "2.0.0",
        "features": [
            "EMA 200 Trend Filter",
            "ATR Volatility Analysis", 
            "ROC Momentum Filter",
            "Volume Confirmation",
            "Time-based Trading Windows",
            "News Event Avoidance",
            "Dynamic Risk Management",
            "Trailing Stops",
            "Performance Analytics",
            "Economic Intelligence Engine",
            "Fundamental Analysis Integration",
            "Real-time News Analysis",
            "Economic Calendar Integration",
            "Central Bank Policy Tracking"
        ]
    }

@api_router.post("/connect")
async def connect_mt5():
    """Connect to MetaTrader 5 with advanced engine"""
    advanced_engine.is_connected = True
    return {
        "connected": True, 
        "login": MT5_LOGIN,
        "engine_version": "Advanced v2.0"
    }

@api_router.get("/account", response_model=AccountInfo)
async def get_account_info():
    """Get enhanced account information"""
    equity = advanced_engine.account_balance + sum([p.get('profit', 0) for p in advanced_engine.positions])
    
    # Calculate advanced metrics
    total_return_pct = ((advanced_engine.account_balance - advanced_engine.initial_balance) / 
                       advanced_engine.initial_balance) * 100
    
    return AccountInfo(
        login=MT5_LOGIN,
        balance=advanced_engine.account_balance,
        equity=equity,
        margin=sum([p.get('volume', 0) * 1000 for p in advanced_engine.positions]) * 0.01,
        free_margin=equity - sum([p.get('volume', 0) * 1000 for p in advanced_engine.positions]) * 0.01,
        margin_level=100.0 if len(advanced_engine.positions) == 0 else (equity / (sum([p.get('volume', 0) * 1000 for p in advanced_engine.positions]) * 0.01)) * 100,
        profit=sum([p.get('profit', 0) for p in advanced_engine.positions]),
        currency="USD",
        server="Demo Advanced",
        company="MetaQuotes Pro",
        total_return_percentage=total_return_pct,
        current_drawdown=advanced_engine.current_drawdown,
        max_drawdown_reached=advanced_engine.max_drawdown_reached
    )

@api_router.get("/market/{symbol}")
async def get_enhanced_market_data(symbol: str):
    """Get enhanced market data with volatility analysis"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    
    # Generate market data using advanced engine
    df_data = advanced_engine.generate_market_data(symbol, 50)
    if isinstance(df_data, tuple):
        df = df_data[0]  # Extract the dataframe from tuple
    else:
        df = df_data  # Backward compatibility
        
    current_price = df['close'].iloc[-1]
    previous_price = df['close'].iloc[-2]
    
    spread = 0.0002 if "USD" in symbol else 0.0001
    
    # Calculate 24h change
    price_change_24h = current_price - previous_price
    price_change_pct = (price_change_24h / previous_price) * 100
    
    # Determine volatility rank
    price_std = df['close'].tail(20).std()
    price_mean = df['close'].tail(20).mean()
    volatility_ratio = price_std / price_mean
    
    if volatility_ratio < 0.001:
        volatility_rank = "LOW"
    elif volatility_ratio > 0.003:
        volatility_rank = "HIGH"
    else:
        volatility_rank = "NORMAL"
    
    return MarketData(
        symbol=symbol,
        bid=current_price,
        ask=current_price + spread,
        spread=spread,
        timestamp=datetime.now(),
        volume=df['volume'].iloc[-1],
        price_change_24h=price_change_24h,
        price_change_percentage=price_change_pct,
        volatility_rank=volatility_rank
    )

@api_router.get("/indicators/{symbol}")
async def get_advanced_indicators(symbol: str):
    """Get advanced technical indicators"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    
    indicators = advanced_engine.calculate_advanced_indicators(symbol)
    return indicators

@api_router.get("/market-conditions/{symbol}")
async def get_market_conditions(symbol: str):
    """Get comprehensive market conditions assessment"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    
    indicators = advanced_engine.calculate_advanced_indicators(symbol)
    conditions = advanced_engine.assess_market_conditions(indicators)
    return conditions

@api_router.get("/signal/{symbol}")
async def get_advanced_signal(symbol: str):
    """Get advanced trading signal with multiple confirmations"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    
    indicators = advanced_engine.calculate_advanced_indicators(symbol)
    conditions = advanced_engine.assess_market_conditions(indicators)
    signal = advanced_engine.generate_advanced_signal(indicators, conditions)
    
    return signal

@api_router.get("/trading-status")
async def get_trading_status():
    """Get comprehensive trading status"""
    should_stop, reason = advanced_engine.should_stop_trading()
    
    return TradingStatus(
        system_status="PAUSED" if should_stop else "ACTIVE",
        trading_allowed=not should_stop,
        session_active=time_manager.is_trading_hours(),
        news_pause=time_manager.should_pause_for_news(),
        drawdown_limit_hit=advanced_engine.current_drawdown > MAX_DRAWDOWN * 100,
        daily_limit_hit=abs(advanced_engine.daily_pnl) / advanced_engine.account_balance >= DAILY_LOSS_LIMIT,
        reason=reason
    )

@api_router.get("/fundamental-analysis/{symbol}")
async def get_fundamental_analysis(symbol: str):
    """Get comprehensive fundamental analysis for a currency pair"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    
    await economic_engine.initialize()
    try:
        fundamental_analysis = await economic_engine.analyze_fundamental_data(symbol)
        return fundamental_analysis
    finally:
        await economic_engine.close()

@api_router.get("/economic-calendar")
async def get_economic_calendar():
    """Get upcoming economic events"""
    await economic_engine.initialize()
    try:
        events = await economic_engine.fetch_economic_calendar_mock()
        return {"events": events, "total_events": len(events)}
    finally:
        await economic_engine.close()

@api_router.get("/market-news")
async def get_market_news():
    """Get latest market news with sentiment analysis"""
    await economic_engine.initialize()
    try:
        news = await economic_engine.fetch_yahoo_finance_news()
        return {"news": news, "total_articles": len(news)}
    finally:
        await economic_engine.close()

@api_router.get("/central-banks")
async def get_central_bank_data():
    """Get central bank policy information"""
    await economic_engine.initialize()
    try:
        cb_actions = await economic_engine.fetch_central_bank_data_mock()
        return {"central_banks": cb_actions, "total_banks": len(cb_actions)}
    finally:
        await economic_engine.close()

@api_router.get("/economic-strength/{currency}")
async def get_economic_strength(currency: str):
    """Get economic strength score for a specific currency"""
    if currency not in ["USD", "EUR", "GBP", "JPY"]:
        raise HTTPException(status_code=400, detail="Currency not supported")
    
    await economic_engine.initialize()
    try:
        strength = economic_engine.calculate_economic_strength(currency)
        return {
            "currency": currency,
            "strength_score": strength,
            "interpretation": "Strong" if strength > 0.3 else "Weak" if strength < -0.3 else "Neutral"
        }
    finally:
        await economic_engine.close()

@api_router.get("/config")
async def get_robot_configuration():
    """Get current robot configuration"""
    config = config_manager.get_config()
    active_features = config_manager.get_active_features()
    complexity_score = config_manager.get_feature_complexity_score()
    
    return {
        "config": config.to_dict(),
        "active_features": active_features,
        "complexity_score": complexity_score,
        "total_features": len(active_features),
        "active_count": sum(active_features.values())
    }

@api_router.post("/config")
async def update_robot_configuration(config_updates: dict):
    """Update robot configuration"""
    success = config_manager.update_config(config_updates)
    
    if success:
        new_config = config_manager.get_config()
        complexity_score = config_manager.get_feature_complexity_score()
        
        return {
            "success": True,
            "message": "Configuration updated successfully",
            "config": new_config.to_dict(),
            "complexity_score": complexity_score
        }
    else:
        return {
            "success": False,
            "message": "Failed to update configuration"
        }

@api_router.get("/config/presets")
async def get_configuration_presets():
    """Get predefined configuration presets"""
    return {
        "simple": {
            "name": "Simple Trading",
            "description": "Basic strategy with minimal complexity",
            "complexity": 3,
            "config": config_manager.get_simple_preset()
        },
        "advanced": {
            "name": "Advanced Trading",
            "description": "Full technical analysis with moderate complexity",
            "complexity": 7,
            "config": config_manager.get_advanced_preset()
        },
        "professional": {
            "name": "Professional Trading",
            "description": "All features enabled for maximum performance",
            "complexity": 10,
            "config": config_manager.get_professional_preset()
        }
    }

@api_router.post("/config/preset/{preset_name}")
async def apply_configuration_preset(preset_name: str):
    """Apply a predefined configuration preset"""
    presets = {
        "simple": config_manager.get_simple_preset(),
        "advanced": config_manager.get_advanced_preset(),
        "professional": config_manager.get_professional_preset()
    }
    
    if preset_name not in presets:
        raise HTTPException(status_code=400, detail="Invalid preset name")
    
    success = config_manager.update_config(presets[preset_name])
    
    if success:
        return {
            "success": True,
            "message": f"{preset_name.title()} preset applied successfully",
            "config": config_manager.get_config().to_dict(),
            "complexity_score": config_manager.get_feature_complexity_score()
        }
    else:
        return {
            "success": False,
            "message": "Failed to apply preset"
        }

@api_router.post("/config/reset")
async def reset_configuration():
    """Reset configuration to defaults"""
    config_manager.reset_to_defaults()
    return {
        "success": True,
        "message": "Configuration reset to defaults",
        "config": config_manager.get_config().to_dict(),
        "complexity_score": config_manager.get_feature_complexity_score()
    }

# Auto-Trading Engine API Endpoints
@api_router.post("/auto-trading/start")
async def start_auto_trading():
    """Start the auto-trading engine"""
    try:
        auto_engine.start_auto_trading()
        return {
            "success": True,
            "message": "Auto-trading engine started successfully",
            "status": auto_engine.get_auto_trading_status().dict()
        }
    except Exception as e:
        logger.error(f"Error starting auto-trading: {e}")
        return {
            "success": False,
            "message": f"Failed to start auto-trading: {str(e)}"
        }

@api_router.post("/auto-trading/stop")
async def stop_auto_trading():
    """Stop the auto-trading engine"""
    try:
        auto_engine.stop_auto_trading()
        return {
            "success": True,
            "message": "Auto-trading engine stopped successfully",
            "status": auto_engine.get_auto_trading_status().dict()
        }
    except Exception as e:
        logger.error(f"Error stopping auto-trading: {e}")
        return {
            "success": False,
            "message": f"Failed to stop auto-trading: {str(e)}"
        }

@api_router.get("/auto-trading/status")
async def get_auto_trading_status():
    """Get current auto-trading status and metrics"""
    try:
        status = auto_engine.get_auto_trading_status()
        history = auto_engine.get_auto_trades_history()
        
        return {
            "status": status.dict(),
            "history": history[-10:] if history else [],  # Last 10 trades
            "total_history_count": len(history),
            "engine_active": auto_engine.is_active
        }
    except Exception as e:
        logger.error(f"Error getting auto-trading status: {e}")
        return {
            "status": {
                "is_active": False,
                "last_analysis": None,
                "total_auto_trades": 0,
                "successful_auto_trades": 0,
                "auto_win_rate": 0.0,
                "current_evaluations": {},
                "next_evaluation": None
            },
            "history": [],
            "total_history_count": 0,
            "engine_active": False
        }

@api_router.get("/auto-trading/evaluations")
async def get_current_evaluations():
    """Get current probability evaluations for all trading pairs"""
    try:
        evaluations = {}
        
        for symbol in TRADING_PAIRS:
            probability = await auto_engine.calculate_trade_probability(symbol)
            evaluations[symbol] = probability.dict()
        
        return {
            "evaluations": evaluations,
            "timestamp": datetime.now().isoformat(),
            "engine_active": auto_engine.is_active
        }
    except Exception as e:
        logger.error(f"Error getting current evaluations: {e}")
        return {
            "evaluations": {},
            "timestamp": datetime.now().isoformat(),
            "engine_active": False,
            "error": str(e)
        }

# Leverage Management API Endpoints
@api_router.get("/leverage/settings")
async def get_leverage_settings():
    """Get current leverage configuration"""
    try:
        config = config_manager.get_config()
        
        return {
            "manual_leverage": config.manual_leverage,
            "max_leverage": config.max_leverage,
            "enable_dynamic_leverage": config.enable_dynamic_leverage,
            "min_probability_for_high_leverage": config.min_probability_for_high_leverage,
            "leverage_multiplier_high_prob": config.leverage_multiplier_high_prob,
            "leverage_multiplier_very_high_prob": config.leverage_multiplier_very_high_prob,
            "min_probability_for_ultra_high_leverage": config.min_probability_for_ultra_high_leverage,
            "leverage_multiplier_ultra_high_prob": config.leverage_multiplier_ultra_high_prob,
            "absolute_max_leverage": config.absolute_max_leverage
        }
    except Exception as e:
        logger.error(f"Error getting leverage settings: {e}")
        return {
            "error": str(e),
            "manual_leverage": 1.0,
            "max_leverage": 10.0,
            "enable_dynamic_leverage": True
        }

@api_router.post("/leverage/settings")
async def update_leverage_settings(leverage_settings: dict):
    """Update leverage configuration"""
    try:
        # Validate leverage settings
        valid_keys = [
            "manual_leverage", "max_leverage", "enable_dynamic_leverage",
            "min_probability_for_high_leverage", "leverage_multiplier_high_prob",
            "leverage_multiplier_very_high_prob", "min_probability_for_ultra_high_leverage",
            "leverage_multiplier_ultra_high_prob", "absolute_max_leverage"
        ]
        
        # Filter only valid keys
        filtered_settings = {k: v for k, v in leverage_settings.items() if k in valid_keys}
        
        # Validate ranges
        if "manual_leverage" in filtered_settings:
            filtered_settings["manual_leverage"] = max(0.1, min(filtered_settings["manual_leverage"], 50.0))
        
        if "max_leverage" in filtered_settings:
            filtered_settings["max_leverage"] = max(1.0, min(filtered_settings["max_leverage"], 100.0))
        
        if "min_probability_for_high_leverage" in filtered_settings:
            filtered_settings["min_probability_for_high_leverage"] = max(0.5, min(filtered_settings["min_probability_for_high_leverage"], 1.0))
        
        if "min_probability_for_ultra_high_leverage" in filtered_settings:
            filtered_settings["min_probability_for_ultra_high_leverage"] = max(0.9, min(filtered_settings["min_probability_for_ultra_high_leverage"], 1.0))
        
        if "absolute_max_leverage" in filtered_settings:
            filtered_settings["absolute_max_leverage"] = max(1.0, min(filtered_settings["absolute_max_leverage"], 500.0))
        
        # Update configuration
        success = config_manager.update_config(filtered_settings)
        
        if success:
            new_config = config_manager.get_config()
            return {
                "success": True,
                "message": "Leverage settings updated successfully",
                "settings": {
                    "manual_leverage": new_config.manual_leverage,
                    "max_leverage": new_config.max_leverage,
                    "enable_dynamic_leverage": new_config.enable_dynamic_leverage,
                    "min_probability_for_high_leverage": new_config.min_probability_for_high_leverage,
                    "leverage_multiplier_high_prob": new_config.leverage_multiplier_high_prob,
                    "leverage_multiplier_very_high_prob": new_config.leverage_multiplier_very_high_prob,
                    "min_probability_for_ultra_high_leverage": new_config.min_probability_for_ultra_high_leverage,
                    "leverage_multiplier_ultra_high_prob": new_config.leverage_multiplier_ultra_high_prob,
                    "absolute_max_leverage": new_config.absolute_max_leverage
                }
            }
        else:
            return {
                "success": False,
                "message": "Failed to update leverage settings"
            }
    except Exception as e:
        logger.error(f"Error updating leverage settings: {e}")
        return {
            "success": False,
            "message": f"Error updating leverage settings: {str(e)}"
        }

@api_router.get("/leverage/current/{symbol}")
async def get_current_leverage_for_symbol(symbol: str):
    """Get the current leverage that would be applied for a symbol based on its probability"""
    try:
        if symbol not in TRADING_PAIRS:
            raise HTTPException(status_code=400, detail="Symbol not supported")
        
        # Calculate current probability
        probability = await auto_engine.calculate_trade_probability(symbol)
        
        # Get configuration
        config = config_manager.get_config()
        
        # Calculate what leverage would be used
        leverage = auto_engine.calculate_dynamic_leverage(probability.success_probability, config)
        
        return {
            "symbol": symbol,
            "current_probability": probability.success_probability,
            "recommended_leverage": leverage,
            "leverage_type": "DYNAMIC" if config.enable_dynamic_leverage else "MANUAL",
            "probability_tier": (
                "ULTRA_HIGH" if probability.success_probability >= config.min_probability_for_ultra_high_leverage else
                "VERY_HIGH" if probability.success_probability >= 0.90 else
                "HIGH" if probability.success_probability >= config.min_probability_for_high_leverage else
                "NORMAL"
            ),
            "base_leverage": config.manual_leverage,
            "max_leverage": config.max_leverage
        }
    except Exception as e:
        logger.error(f"Error getting current leverage for {symbol}: {e}")
        return {
            "symbol": symbol,
            "error": str(e),
            "recommended_leverage": 1.0,
            "leverage_type": "ERROR"
        }

@api_router.get("/performance")
async def get_performance_metrics():
    """Get comprehensive performance metrics"""
    return advanced_engine.calculate_performance_metrics()

@api_router.get("/positions")
async def get_enhanced_positions():
    """Get enhanced position information"""
    enhanced_positions = []
    
    for pos in advanced_engine.positions:
        # Calculate enhanced metrics
        profit_pct = (pos.get('profit', 0) / (pos.get('volume', 1) * pos.get('open_price', 1) * 1000)) * 100
        
        enhanced_pos = Position(
            id=pos.get('id', str(uuid.uuid4())),
            symbol=pos.get('symbol', ''),
            type=pos.get('type', ''),
            volume=pos.get('volume', 0),
            open_price=pos.get('open_price', 0),
            current_price=pos.get('current_price', 0),
            profit=pos.get('profit', 0),
            profit_percentage=profit_pct,
            open_time=pos.get('open_time', datetime.now()),
            stop_loss=pos.get('stop_loss'),
            take_profit=pos.get('take_profit'),
            trailing_stop_active=pos.get('trailing_stop_active', False),
            breakeven_moved=pos.get('breakeven_moved', False),
            atr_at_entry=pos.get('atr_at_entry', 0),
            risk_reward_ratio=pos.get('risk_reward_ratio', 0)
        )
        
        enhanced_positions.append(enhanced_pos)
    
    return enhanced_positions

@api_router.get("/risk")
async def get_enhanced_risk_metrics():
    """Get enhanced risk management metrics"""
    should_stop, reason = advanced_engine.should_stop_trading()
    
    # Calculate risk score (1-10)
    risk_factors = [
        advanced_engine.current_drawdown / 10,  # Drawdown factor
        abs(advanced_engine.daily_pnl) / (advanced_engine.account_balance * 0.05),  # Daily loss factor
        len(advanced_engine.positions) / MAX_POSITIONS,  # Position factor
    ]
    
    risk_score = max(1, min(10, int(sum(risk_factors) * 3)))
    
    # Determine drawdown status
    if advanced_engine.current_drawdown < 3:
        drawdown_status = "OK"
    elif advanced_engine.current_drawdown < 7:
        drawdown_status = "WARNING"
    else:
        drawdown_status = "CRITICAL"
    
    daily_pnl_pct = (advanced_engine.daily_pnl / advanced_engine.account_balance) * 100
    
    return EnhancedRiskMetrics(
        daily_pnl=advanced_engine.daily_pnl,
        daily_pnl_percentage=daily_pnl_pct,
        total_positions=len(advanced_engine.positions),
        risk_per_trade=MAX_RISK_PER_TRADE * 100,
        remaining_daily_risk=max(0, DAILY_LOSS_LIMIT * 100 - abs(daily_pnl_pct)),
        can_trade=not should_stop,
        current_drawdown=advanced_engine.current_drawdown,
        max_drawdown=advanced_engine.max_drawdown_reached,
        drawdown_status=drawdown_status,
        trading_session_active=time_manager.is_trading_hours(),
        news_restriction_active=time_manager.should_pause_for_news(),
        volatility_condition="NORMAL",  # Would be determined by market analysis
        overall_risk_score=risk_score
    )

@api_router.post("/trade/{symbol}")
async def execute_advanced_trade(symbol: str, force: bool = False):
    """Execute trade with advanced signal analysis AND fundamental analysis"""
    if symbol not in TRADING_PAIRS:
        raise HTTPException(status_code=400, detail="Symbol not supported")
    
    # Check if trading is allowed
    should_stop, stop_reason = advanced_engine.should_stop_trading()
    if should_stop and not force:
        return {"success": False, "message": f"Trading stopped: {stop_reason}"}
    
    # Get advanced technical signal
    indicators = advanced_engine.calculate_advanced_indicators(symbol)
    conditions = advanced_engine.assess_market_conditions(indicators)
    technical_signal = advanced_engine.generate_advanced_signal(indicators, conditions)
    
    # Get fundamental analysis
    await economic_engine.initialize()
    try:
        fundamental_analysis = await economic_engine.analyze_fundamental_data(symbol)
    finally:
        await economic_engine.close()
    
    # Check if fundamental analysis suggests avoiding trading
    if fundamental_analysis.should_avoid_trading and not force:
        return {
            "success": False,
            "message": f"Fundamental analysis suggests avoiding trading: {fundamental_analysis.reason_to_avoid}",
            "fundamental_analysis": {
                "overall_bias": fundamental_analysis.overall_bias,
                "confidence": fundamental_analysis.confidence,
                "risk_level": fundamental_analysis.news_risk_level,
                "upcoming_events": len(fundamental_analysis.upcoming_events)
            }
        }
    
    # Combine technical and fundamental signals
    technical_confidence = technical_signal.confidence
    fundamental_confidence = fundamental_analysis.confidence
    
    # Check signal alignment
    technical_bias = technical_signal.signal
    fundamental_bias = fundamental_analysis.overall_bias
    
    signals_aligned = False
    combined_confidence = 0.0
    
    if technical_bias in ["BUY", "SELL"] and fundamental_bias != "NEUTRAL":
        # Check if signals are in the same direction
        if ((technical_bias == "BUY" and fundamental_bias == "BULLISH") or
            (technical_bias == "SELL" and fundamental_bias == "BEARISH")):
            signals_aligned = True
            combined_confidence = (technical_confidence * 0.6 + fundamental_confidence * 0.4)
        else:
            # Signals conflict
            signals_aligned = False
            combined_confidence = abs(technical_confidence - fundamental_confidence) * 0.5
    else:
        # One signal is neutral
        combined_confidence = max(technical_confidence, fundamental_confidence) * 0.7
    
    # Check combined signal quality
    if technical_signal.signal == "HOLD" and fundamental_bias == "NEUTRAL" and not force:
        return {
            "success": False, 
            "message": "Both technical and fundamental analysis suggest HOLD",
            "signal_analysis": {
                "technical": {
                    "signal": technical_signal.signal,
                    "confidence": technical_confidence,
                    "reasons": technical_signal.entry_reasons,
                    "warnings": technical_signal.warning_flags
                },
                "fundamental": {
                    "bias": fundamental_bias,
                    "confidence": fundamental_confidence,
                    "risk_level": fundamental_analysis.news_risk_level
                },
                "combined_confidence": combined_confidence,
                "signals_aligned": signals_aligned
            }
        }
    
    # Check market conditions with fundamental overlay
    if conditions.overall_condition == "POOR" and fundamental_analysis.news_risk_level == "HIGH" and not force:
        return {
            "success": False,
            "message": "Poor technical conditions + high fundamental risk",
            "conditions": {
                "technical_condition": conditions.overall_condition,
                "fundamental_risk": fundamental_analysis.news_risk_level,
                "upcoming_events": len(fundamental_analysis.upcoming_events)
            }
        }
    
    # Execute trade with enhanced parameters
    market_data = await get_enhanced_market_data(symbol)
    
    # Calculate position size with fundamental multipliers
    base_volume = 0.1
    technical_multiplier = technical_signal.position_size_multiplier
    fundamental_multiplier = fundamental_analysis.position_size_multiplier
    
    # Combine multipliers
    if signals_aligned:
        combined_multiplier = min(1.5, technical_multiplier * fundamental_multiplier * 1.2)
    else:
        combined_multiplier = min(1.0, (technical_multiplier + fundamental_multiplier) / 2 * 0.8)
    
    volume = base_volume * combined_multiplier
    volume = max(0.01, min(volume, 1.0))
    
    # Determine entry direction
    final_signal = technical_bias
    if technical_bias == "HOLD" and fundamental_bias != "NEUTRAL":
        final_signal = "BUY" if fundamental_bias == "BULLISH" else "SELL"
    elif technical_bias == "HOLD" and force:
        final_signal = "BUY" if indicators.rsi < 50 else "SELL"
    
    # Determine entry price
    if final_signal == "BUY":
        position_type = "BUY"
        open_price = market_data.ask
        current_price = market_data.ask
    else:
        position_type = "SELL" 
        open_price = market_data.bid
        current_price = market_data.bid
    
    # Calculate dynamic stop loss and take profit with fundamental adjustment
    pip_value = 0.01 if symbol == "USDJPY" else 0.0001
    base_sl_pips = technical_signal.stop_loss_pips
    base_tp_pips = technical_signal.take_profit_pips
    
    # Adjust based on fundamental risk
    if fundamental_analysis.news_risk_level == "HIGH":
        base_sl_pips *= 0.8  # Tighter stop loss
        base_tp_pips *= 0.8  # Tighter take profit
    elif signals_aligned and combined_confidence > 0.7:
        base_tp_pips *= 1.2  # Wider take profit for strong signals
    
    stop_distance = base_sl_pips * pip_value
    profit_distance = base_tp_pips * pip_value
    
    if position_type == "BUY":
        stop_loss = open_price - stop_distance
        take_profit = open_price + profit_distance
    else:
        stop_loss = open_price + stop_distance
        take_profit = open_price - profit_distance
    
    # Create enhanced position with configuration-based features
    from robot_config import config_manager
    config = config_manager.get_config()
    
    position = {
        "id": str(uuid.uuid4()),
        "symbol": symbol,
        "type": position_type,
        "volume": volume,
        "open_price": open_price,
        "current_price": current_price,
        "profit": 0.0,
        "open_time": datetime.now(),
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "trailing_stop_active": config.enable_trailing_stops,
        "breakeven_moved": False,
        "atr_at_entry": indicators.atr,
        "risk_reward_ratio": base_tp_pips / base_sl_pips,
        
        # Technical analysis data
        "technical_signal_confidence": technical_confidence,
        "technical_entry_reasons": technical_signal.entry_reasons,
        "technical_warnings": technical_signal.warning_flags,
        
        # Fundamental analysis data (if enabled)
        "fundamental_bias": fundamental_bias if config.enable_fundamental_analysis else "NEUTRAL",
        "fundamental_confidence": fundamental_confidence if config.enable_fundamental_analysis else 0.0,
        "fundamental_risk_level": fundamental_analysis.news_risk_level if config.enable_fundamental_analysis else "LOW",
        "economic_events_count": len(fundamental_analysis.upcoming_events) if config.enable_fundamental_analysis else 0,
        "news_sentiment": (sum([news.sentiment_score for news in fundamental_analysis.recent_news]) / 
                         max(len(fundamental_analysis.recent_news), 1)) if config.enable_fundamental_analysis else 0.0,
        
        # Combined analysis
        "signals_aligned": signals_aligned,
        "combined_confidence": combined_confidence,
        "position_multipliers": {
            "technical": technical_multiplier,
            "fundamental": fundamental_multiplier if config.enable_fundamental_analysis else 1.0,
            "combined": combined_multiplier
        },
        
        # Enhanced features (if enabled)
        "support_level": indicators.support_level if config.enable_support_resistance else None,
        "resistance_level": indicators.resistance_level if config.enable_support_resistance else None,
        "fibonacci_levels": indicators.fibonacci_levels if config.enable_fibonacci_levels else []
    }
    
    advanced_engine.positions.append(position)
    
    # Save to database (without ObjectId)
    position_dict = position.copy()
    position_dict.pop('_id', None)  # Remove MongoDB ObjectId if present
    await db.trades.insert_one(position_dict)
    
    # Broadcast update
    await manager.broadcast(json.dumps({
        "type": "new_position",
        "data": position
    }, cls=DateTimeEncoder))
    
    return {
        "success": True,
        "position": position,
        "analysis": {
            "technical": {
                "signal": technical_signal.signal,
                "confidence": technical_confidence,
                "market_conditions": conditions.overall_condition,
                "entry_reasons": technical_signal.entry_reasons,
                "warnings": technical_signal.warning_flags
            },
            "fundamental": {
                "bias": fundamental_bias,
                "confidence": fundamental_confidence,
                "risk_level": fundamental_analysis.news_risk_level,
                "upcoming_events": len(fundamental_analysis.upcoming_events),
                "should_avoid": fundamental_analysis.should_avoid_trading,
                "reason_to_avoid": fundamental_analysis.reason_to_avoid
            },
            "combined": {
                "signals_aligned": signals_aligned,
                "combined_confidence": combined_confidence,
                "final_decision": f"{position_type} with {combined_confidence:.1%} confidence"
            }
        }
    }

@api_router.post("/close/{position_id}")
async def close_enhanced_position(position_id: str):
    """Close position with enhanced tracking"""
    position = next((p for p in advanced_engine.positions if p['id'] == position_id), None)
    if not position:
        return {"success": False, "message": "Position not found"}
    
    # Update final profit and account balance
    final_profit = position['profit']
    advanced_engine.account_balance += final_profit
    advanced_engine.daily_pnl += final_profit
    
    # Add to closed trades for performance tracking
    closed_trade = position.copy()
    closed_trade['close_time'] = datetime.now()
    closed_trade['final_profit'] = final_profit
    advanced_engine.closed_trades.append(closed_trade)
    
    # Remove from positions
    advanced_engine.positions.remove(position)
    
    # Update database
    await db.trades.update_one(
        {"id": position_id},
        {"$set": {"status": "CLOSED", "close_time": datetime.now(), "profit": final_profit}}
    )
    
    # Broadcast update
    await manager.broadcast(json.dumps({
        "type": "position_closed",
        "position_id": position_id,
        "final_profit": final_profit
    }, cls=DateTimeEncoder))
    
    return {"success": True, "final_profit": final_profit}

# Enhanced WebSocket endpoint
@app.websocket("/ws")
async def enhanced_websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Send comprehensive real-time updates
            for symbol in TRADING_PAIRS:
                # Get all data
                market_data = await get_enhanced_market_data(symbol)
                indicators = advanced_engine.calculate_advanced_indicators(symbol)
                conditions = advanced_engine.assess_market_conditions(indicators)
                signal = advanced_engine.generate_advanced_signal(indicators, conditions)
                
                await manager.send_personal_message(json.dumps({
                    "type": "enhanced_market_update",
                    "symbol": symbol,
                    "market_data": market_data.dict(),
                    "indicators": indicators.dict(),
                    "conditions": conditions.dict(),
                    "signal": signal.dict()
                }, cls=DateTimeEncoder), websocket)
            
            # Update positions and check for trailing stops
            advanced_engine.update_positions()
            if config_manager.get_config().enable_trailing_stops:
                advanced_engine.update_positions_with_trailing_stops()
            
            # Send enhanced position and risk updates
            positions = await get_enhanced_positions()
            risk_metrics = await get_enhanced_risk_metrics()
            performance = advanced_engine.calculate_performance_metrics()
            trading_status = await get_trading_status()
            
            # Get auto-trading status
            auto_trading_status = None
            try:
                auto_trading_status = auto_engine.get_auto_trading_status()
                if hasattr(auto_trading_status, 'dict'):
                    auto_trading_status = auto_trading_status.dict()
                else:
                    auto_trading_status = auto_trading_status.__dict__
            except Exception as e:
                logger.error(f"Error getting auto-trading status: {e}")
                auto_trading_status = {
                    "is_active": False,
                    "last_analysis": None,
                    "total_auto_trades": 0,
                    "successful_auto_trades": 0,
                    "auto_win_rate": 0.0
                }
            
            await manager.send_personal_message(json.dumps({
                "type": "enhanced_status_update",
                "positions": [p.dict() for p in positions],
                "risk_metrics": risk_metrics.dict(),
                "performance": performance.dict(),
                "trading_status": trading_status.dict(),
                "auto_trading_status": auto_trading_status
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
    """Initialize advanced trading engine on startup"""
    advanced_engine.is_connected = True
    logger.info("Advanced Trading Robot v2.0 initialized successfully")
    logger.info("Features: EMA Trend Filter, ATR Volatility, ROC Momentum, Volume Confirmation")
    logger.info("Risk Management: Dynamic TP/SL, Trailing Stops, Drawdown Protection")
    
    # Start auto-trading background task
    asyncio.create_task(auto_trading_background_task())

async def auto_trading_background_task():
    """Background task to run auto-trading analysis and execution"""
    logger.info("🤖 Auto-trading background task started")
    
    while True:
        try:
            if auto_engine.is_active:
                await auto_engine.auto_trade_cycle()
                
                # Broadcast auto-trading status update
                try:
                    status = auto_engine.get_auto_trading_status()
                    await manager.broadcast(json.dumps({
                        "type": "auto_trading_update",
                        "status": status.dict() if hasattr(status, 'dict') else status.__dict__,
                        "timestamp": datetime.now().isoformat()
                    }, cls=DateTimeEncoder))
                except Exception as broadcast_error:
                    logger.error(f"Error broadcasting auto-trading update: {broadcast_error}")
            
            # Wait before next cycle (auto_engine.evaluation_interval seconds)
            await asyncio.sleep(getattr(auto_engine, 'evaluation_interval', 60))
            
        except Exception as e:
            logger.error(f"Error in auto-trading background task: {e}")
            await asyncio.sleep(30)  # Wait 30 seconds on error before retrying

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()