"""
Advanced Trading Engine with Professional Features
Includes trend filters, volatility analysis, time management, and advanced risk management
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta, time
import pytz
from typing import List, Dict, Optional, Tuple
from ta.trend import EMAIndicator
from ta.volatility import AverageTrueRange
from ta.momentum import ROCIndicator
try:
    from ta.volume import ChaikinMoneyFlowIndicator, VolumeSMAIndicator
except ImportError:
    # Fallback if VolumeSMAIndicator is not available
    class VolumeSMAIndicator:
        def __init__(self, close, volume, window=20):
            self.volume = volume
            self.window = window
        
        def volume_sma(self):
            return pd.Series(self.volume).rolling(self.window).mean()
    
    from ta.volume import ChaikinMoneyFlowIndicator
import logging
from pydantic import BaseModel
import random
import math

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedTechnicalIndicators(BaseModel):
    symbol: str
    timestamp: datetime
    
    # Basic indicators
    rsi: float
    macd: float
    macd_signal: float
    macd_histogram: float
    chaikin_oscillator: float
    
    # Advanced trend indicators
    ema_200: float
    ema_50: float
    trend_direction: str  # BULLISH, BEARISH, SIDEWAYS
    trend_strength: float  # 0-1
    
    # Volatility indicators
    atr: float
    atr_normalized: float  # ATR relative to price
    volatility_regime: str  # LOW, NORMAL, HIGH
    
    # Momentum indicators
    roc: float
    momentum_score: float  # -1 to 1
    
    # Volume indicators
    volume_sma: float
    volume_ratio: float  # current volume / SMA volume
    volume_confirmation: bool
    
    # Market structure
    support_level: Optional[float] = None
    resistance_level: Optional[float] = None
    fibonacci_levels: List[float] = []
    price_position: str  # ABOVE_RESISTANCE, BELOW_SUPPORT, BETWEEN

class MarketConditions(BaseModel):
    is_trending: bool
    trend_direction: str
    volatility_suitable: bool
    volume_adequate: bool
    time_window_open: bool
    news_restriction: bool
    market_structure_favorable: bool
    overall_condition: str  # EXCELLENT, GOOD, MODERATE, POOR

class AdvancedTradeSignal(BaseModel):
    symbol: str
    signal: str  # BUY, SELL, HOLD
    confidence: float  # 0-1
    entry_reasons: List[str]
    warning_flags: List[str]
    
    # Dynamic risk parameters
    stop_loss_pips: float
    take_profit_pips: float
    position_size_multiplier: float  # 0.5-1.5 based on conditions
    
    timestamp: datetime

class PerformanceMetrics(BaseModel):
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    average_win: float
    average_loss: float
    profit_factor: float
    sharpe_ratio: float
    max_drawdown: float
    current_drawdown: float
    total_return: float
    
class TradingTimeManager:
    """Manages trading hours and time-based restrictions"""
    
    def __init__(self):
        self.est_tz = pytz.timezone('US/Eastern')
        
    def is_trading_hours(self) -> bool:
        """Check if current time is within trading hours"""
        now_est = datetime.now(self.est_tz).time()
        
        # Session 1: 9:30 AM - 11:30 AM EST
        session1_start = time(9, 30)
        session1_end = time(11, 30)
        
        # Session 2: 2:00 PM - 4:00 PM EST  
        session2_start = time(14, 0)
        session2_end = time(16, 0)
        
        return ((session1_start <= now_est <= session1_end) or 
                (session2_start <= now_est <= session2_end))
    
    def is_near_market_close(self) -> bool:
        """Check if we're within 30 minutes of market close"""
        now_est = datetime.now(self.est_tz).time()
        close_time = time(16, 0)
        cutoff_time = time(15, 30)  # 30 minutes before close
        
        return cutoff_time <= now_est <= close_time
    
    def should_pause_for_news(self) -> bool:
        """Check if we should pause trading due to news events"""
        # This would typically connect to an economic calendar API
        # For now, simulate high-impact news times
        now_est = datetime.now(self.est_tz).time()
        
        # Simulate news events at typical times
        high_impact_times = [
            (time(8, 30), time(9, 0)),   # Pre-market news
            (time(10, 0), time(10, 30)), # Economic data
            (time(14, 0), time(14, 30)), # Fed announcements
        ]
        
        for start_time, end_time in high_impact_times:
            if start_time <= now_est <= end_time:
                return True
        
        return False

class AdvancedTradingEngine:
    """Professional-grade trading engine with advanced features"""
    
    def __init__(self):
        self.time_manager = TradingTimeManager()
        self.account_balance = 10000.0
        self.initial_balance = 10000.0
        self.positions = []
        self.closed_trades = []
        self.daily_pnl = 0.0
        self.max_drawdown_reached = 0.0
        self.current_drawdown = 0.0
        self.is_connected = False
        
        # Performance tracking
        self.performance_metrics = PerformanceMetrics(
            total_trades=0, winning_trades=0, losing_trades=0,
            win_rate=0.0, average_win=0.0, average_loss=0.0,
            profit_factor=0.0, sharpe_ratio=0.0, max_drawdown=0.0,
            current_drawdown=0.0, total_return=0.0
        )
        
    def generate_market_data(self, symbol: str, periods: int = 200) -> pd.DataFrame:
        """Generate realistic market data for analysis"""
        base_prices = {
            "USDJPY": 150.25,
            "EURUSD": 1.0875,
            "GBPUSD": 1.2650
        }
        
        base_price = base_prices.get(symbol, 1.0000)
        
        # Generate more realistic price movement with trend
        np.random.seed(hash(symbol + str(datetime.now().hour)) % 2**32)
        
        # Create trending price data
        trend_strength = random.uniform(-0.0002, 0.0002)
        volatility = random.uniform(0.0001, 0.0005)
        
        prices = [base_price]
        volumes = []
        
        for i in range(periods - 1):
            # Add trend + random walk
            change = trend_strength + np.random.normal(0, volatility)
            new_price = prices[-1] * (1 + change)
            prices.append(new_price)
            
            # Generate realistic volume
            base_volume = random.uniform(1000, 5000)
            volume_variation = random.uniform(0.5, 1.5)
            volumes.append(base_volume * volume_variation)
        
        # Add final volume
        volumes.append(random.uniform(1000, 5000))
        
        # Create OHLC data
        df = pd.DataFrame({
            'close': prices,
            'volume': volumes
        })
        
        # Generate OHLC from close prices
        df['high'] = df['close'] * (1 + np.abs(np.random.normal(0, 0.0002, len(df))))
        df['low'] = df['close'] * (1 - np.abs(np.random.normal(0, 0.0002, len(df))))
        df['open'] = df['close'].shift(1).fillna(df['close'].iloc[0])
        
        # Calculate support/resistance and Fibonacci levels if enabled
        from robot_config import config_manager
        config = config_manager.get_config()
        
        if config.enable_support_resistance or config.enable_fibonacci_levels:
            support_level, resistance_level = self.find_support_resistance_levels(df)
            
            if config.enable_fibonacci_levels:
                fibonacci_levels = self.calculate_fibonacci_levels(symbol, resistance_level, support_level)
            else:
                fibonacci_levels = []
        else:
            support_level = None
            resistance_level = None
            fibonacci_levels = []
        
        return df, support_level, resistance_level, fibonacci_levels
    
    def calculate_advanced_indicators(self, symbol: str) -> AdvancedTechnicalIndicators:
        """Calculate all advanced technical indicators"""
        
        # Generate market data with enhanced features
        df, support_level, resistance_level, fibonacci_levels = self.generate_market_data(symbol, 200)
        
        # Basic indicators (from existing system)
        from ta.momentum import RSIIndicator
        from ta.trend import MACD
        from ta.volume import ChaikinMoneyFlowIndicator
        
        rsi_indicator = RSIIndicator(close=df['close'], window=14)
        macd_indicator = MACD(close=df['close'])
        chaikin_indicator = ChaikinMoneyFlowIndicator(
            high=df['high'], low=df['low'], close=df['close'], volume=df['volume']
        )
        
        # Advanced trend indicators
        ema_200 = EMAIndicator(close=df['close'], window=200).ema_indicator().iloc[-1]
        ema_50 = EMAIndicator(close=df['close'], window=50).ema_indicator().iloc[-1]
        current_price = df['close'].iloc[-1]
        
        # Determine trend
        if current_price > ema_200 and ema_50 > ema_200:
            trend_direction = "BULLISH"
            trend_strength = min(1.0, (current_price - ema_200) / ema_200 * 100)
        elif current_price < ema_200 and ema_50 < ema_200:
            trend_direction = "BEARISH" 
            trend_strength = min(1.0, (ema_200 - current_price) / ema_200 * 100)
        else:
            trend_direction = "SIDEWAYS"
            trend_strength = 0.3
        
        # Volatility indicators
        atr_indicator = AverageTrueRange(high=df['high'], low=df['low'], close=df['close'], window=14)
        atr = atr_indicator.average_true_range().iloc[-1]
        atr_normalized = atr / current_price
        
        # Classify volatility regime
        if atr_normalized < 0.001:
            volatility_regime = "LOW"
        elif atr_normalized > 0.003:
            volatility_regime = "HIGH"
        else:
            volatility_regime = "NORMAL"
        
        # Momentum indicators
        roc_indicator = ROCIndicator(close=df['close'], window=10)
        roc = roc_indicator.roc().iloc[-1]
        momentum_score = np.tanh(roc / 10)  # Normalize to -1, 1
        
        # Volume indicators
        volume_sma_indicator = VolumeSMAIndicator(close=df['close'], volume=df['volume'], window=20)
        volume_sma = volume_sma_indicator.volume_sma().iloc[-1]
        current_volume = df['volume'].iloc[-1]
        volume_ratio = current_volume / volume_sma if volume_sma > 0 else 1.0
        volume_confirmation = volume_ratio > 1.2
        
        # Support/Resistance levels (enhanced)
        if support_level is None or resistance_level is None:
            recent_highs = df['high'].tail(50)
            recent_lows = df['low'].tail(50)
            resistance_level = recent_highs.quantile(0.95)
            support_level = recent_lows.quantile(0.05)
        
        # Determine price position
        if current_price > resistance_level:
            price_position = "ABOVE_RESISTANCE"
        elif current_price < support_level:
            price_position = "BELOW_SUPPORT"
        else:
            price_position = "BETWEEN"
        
        # Fibonacci levels (enhanced)
        if not fibonacci_levels:
            # Generate basic fibonacci levels
            price_range = resistance_level - support_level
            fibonacci_levels = [
                support_level + price_range * 0.236,
                support_level + price_range * 0.382,
                support_level + price_range * 0.618,
            ]
        
        return AdvancedTechnicalIndicators(
            symbol=symbol,
            timestamp=datetime.now(),
            rsi=rsi_indicator.rsi().iloc[-1],
            macd=macd_indicator.macd().iloc[-1],
            macd_signal=macd_indicator.macd_signal().iloc[-1],
            macd_histogram=macd_indicator.macd_diff().iloc[-1],
            chaikin_oscillator=chaikin_indicator.chaikin_money_flow().iloc[-1],
            ema_200=ema_200,
            ema_50=ema_50,
            trend_direction=trend_direction,
            trend_strength=trend_strength,
            atr=atr,
            atr_normalized=atr_normalized,
            volatility_regime=volatility_regime,
            roc=roc,
            momentum_score=momentum_score,
            volume_sma=volume_sma,
            volume_ratio=volume_ratio,
            volume_confirmation=volume_confirmation,
            support_level=support_level,
            resistance_level=resistance_level,
            fibonacci_levels=fibonacci_levels,
            price_position=price_position
        )
    
    def assess_market_conditions(self, indicators: AdvancedTechnicalIndicators) -> MarketConditions:
        """Assess overall market conditions for trading"""
        
        # Trend assessment
        is_trending = indicators.trend_direction in ["BULLISH", "BEARISH"] and indicators.trend_strength > 0.3
        
        # Volatility assessment
        volatility_suitable = indicators.volatility_regime == "NORMAL"
        
        # Volume assessment
        volume_adequate = indicators.volume_confirmation
        
        # Time window assessment
        time_window_open = (self.time_manager.is_trading_hours() and 
                           not self.time_manager.is_near_market_close())
        
        # News restriction
        news_restriction = self.time_manager.should_pause_for_news()
        
        # Market structure assessment
        market_structure_favorable = indicators.price_position == "BETWEEN"
        
        # Overall condition scoring
        score = sum([
            is_trending * 2,
            volatility_suitable * 2,
            volume_adequate * 1,
            time_window_open * 2,
            not news_restriction * 1,
            market_structure_favorable * 1
        ])
        
        if score >= 7:
            overall_condition = "EXCELLENT"
        elif score >= 5:
            overall_condition = "GOOD"
        elif score >= 3:
            overall_condition = "MODERATE"
        else:
            overall_condition = "POOR"
        
        return MarketConditions(
            is_trending=is_trending,
            trend_direction=indicators.trend_direction,
            volatility_suitable=volatility_suitable,
            volume_adequate=volume_adequate,
            time_window_open=time_window_open,
            news_restriction=news_restriction,
            market_structure_favorable=market_structure_favorable,
            overall_condition=overall_condition
        )
    
    def generate_advanced_signal(self, indicators: AdvancedTechnicalIndicators, 
                                market_conditions: MarketConditions) -> AdvancedTradeSignal:
        """Generate advanced trading signal with multiple confirmations"""
        
        entry_reasons = []
        warning_flags = []
        confidence = 0.0
        
        # Basic RSI + MACD + Chaikin analysis
        buy_signals = 0
        sell_signals = 0
        
        # RSI analysis
        if indicators.rsi < 40:
            buy_signals += 1
            entry_reasons.append(f"RSI oversold ({indicators.rsi:.1f})")
        elif indicators.rsi > 60:
            sell_signals += 1
            entry_reasons.append(f"RSI overbought ({indicators.rsi:.1f})")
        
        # MACD analysis
        if indicators.macd_histogram > 0:
            buy_signals += 1
            entry_reasons.append("MACD bullish crossover")
        else:
            sell_signals += 1
            entry_reasons.append("MACD bearish crossover")
        
        # Chaikin analysis
        if indicators.chaikin_oscillator > 0:
            buy_signals += 1
            entry_reasons.append("Positive money flow")
        else:
            sell_signals += 1
            entry_reasons.append("Negative money flow")
        
        # Advanced filters
        
        # 1. Trend filter (EMA 200)
        if indicators.trend_direction == "BULLISH" and buy_signals > sell_signals:
            confidence += 0.3
            entry_reasons.append("Aligned with bullish trend")
        elif indicators.trend_direction == "BEARISH" and sell_signals > buy_signals:
            confidence += 0.3
            entry_reasons.append("Aligned with bearish trend")
        else:
            warning_flags.append("Signal against trend")
        
        # 2. Volatility filter
        if not market_conditions.volatility_suitable:
            warning_flags.append(f"Unsuitable volatility ({indicators.volatility_regime})")
        else:
            confidence += 0.2
        
        # 3. Volume confirmation
        if indicators.volume_confirmation:
            confidence += 0.2
            entry_reasons.append("Volume confirmation")
        else:
            warning_flags.append("Low volume")
        
        # 4. Momentum filter
        if abs(indicators.momentum_score) > 0.3:
            confidence += 0.1
            entry_reasons.append(f"Strong momentum ({indicators.momentum_score:.2f})")
        
        # 5. Time window
        if not market_conditions.time_window_open:
            warning_flags.append("Outside trading hours")
        
        # 6. News filter
        if market_conditions.news_restriction:
            warning_flags.append("News event nearby")
        
        # Determine signal
        if buy_signals >= 2 and market_conditions.overall_condition in ["EXCELLENT", "GOOD"]:
            signal = "BUY"
            confidence += buy_signals / 3.0 * 0.3
        elif sell_signals >= 2 and market_conditions.overall_condition in ["EXCELLENT", "GOOD"]:
            signal = "SELL"
            confidence += sell_signals / 3.0 * 0.3
        else:
            signal = "HOLD"
            confidence = 0.3
        
        # Dynamic stop loss and take profit based on ATR
        base_sl_pips = 20
        base_tp_pips = 40
        
        atr_multiplier = 1.0 + (indicators.atr_normalized * 100)  # Scale with volatility
        stop_loss_pips = base_sl_pips * atr_multiplier
        take_profit_pips = base_tp_pips * atr_multiplier
        
        # Position size multiplier based on confidence and conditions
        if market_conditions.overall_condition == "EXCELLENT":
            position_size_multiplier = 1.2
        elif market_conditions.overall_condition == "GOOD":
            position_size_multiplier = 1.0
        elif market_conditions.overall_condition == "MODERATE":
            position_size_multiplier = 0.7
        else:
            position_size_multiplier = 0.5
        
        # Adjust for warning flags
        if len(warning_flags) > 2:
            position_size_multiplier *= 0.5
            confidence *= 0.7
        
        return AdvancedTradeSignal(
            symbol=indicators.symbol,
            signal=signal,
            confidence=min(1.0, confidence),
            entry_reasons=entry_reasons,
            warning_flags=warning_flags,
            stop_loss_pips=stop_loss_pips,
            take_profit_pips=take_profit_pips,
            position_size_multiplier=position_size_multiplier,
            timestamp=datetime.now()
        )
    
    def calculate_performance_metrics(self) -> PerformanceMetrics:
        """Calculate comprehensive performance metrics"""
        
        if not self.closed_trades:
            return self.performance_metrics
        
        # Basic metrics
        total_trades = len(self.closed_trades)
        winning_trades = sum(1 for trade in self.closed_trades if trade.get('profit', 0) > 0)
        losing_trades = total_trades - winning_trades
        
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Profit metrics
        profits = [trade.get('profit', 0) for trade in self.closed_trades]
        winning_profits = [p for p in profits if p > 0]
        losing_profits = [p for p in profits if p < 0]
        
        average_win = np.mean(winning_profits) if winning_profits else 0
        average_loss = abs(np.mean(losing_profits)) if losing_profits else 0
        
        profit_factor = (sum(winning_profits) / abs(sum(losing_profits))) if losing_profits else 0
        
        # Total return
        total_return = (self.account_balance - self.initial_balance) / self.initial_balance * 100
        
        # Drawdown calculation
        running_balance = self.initial_balance
        peak_balance = self.initial_balance
        max_drawdown = 0
        
        for trade in self.closed_trades:
            running_balance += trade.get('profit', 0)
            if running_balance > peak_balance:
                peak_balance = running_balance
            
            drawdown = (peak_balance - running_balance) / peak_balance * 100
            max_drawdown = max(max_drawdown, drawdown)
        
        current_drawdown = (peak_balance - self.account_balance) / peak_balance * 100
        
        # Sharpe Ratio (simplified)
        if len(profits) > 1:
            returns_std = np.std(profits)
            sharpe_ratio = (np.mean(profits) / returns_std) if returns_std > 0 else 0
        else:
            sharpe_ratio = 0
        
        self.performance_metrics = PerformanceMetrics(
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=win_rate,
            average_win=average_win,
            average_loss=average_loss,
            profit_factor=profit_factor,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown,
            current_drawdown=current_drawdown,
            total_return=total_return
        )
        
        return self.performance_metrics
    
    def should_stop_trading(self) -> Tuple[bool, str]:
        """Check if trading should be stopped due to drawdown or other conditions"""
        
        # Maximum drawdown check (10%)
        if self.current_drawdown > 10.0:
            return True, f"Maximum drawdown exceeded: {self.current_drawdown:.2f}%"
        
        # Daily loss limit check
        daily_loss_pct = abs(self.daily_pnl) / self.account_balance * 100
        if self.daily_pnl < 0 and daily_loss_pct >= 5.0:
            return True, f"Daily loss limit reached: {daily_loss_pct:.2f}%"
        
        # Performance degradation check
        metrics = self.calculate_performance_metrics()
        if metrics.total_trades > 20:  # Only after sufficient trades
            if metrics.win_rate < 0.3:  # Less than 30% win rate
                return True, f"Poor win rate: {metrics.win_rate:.2f}"
            
            if metrics.sharpe_ratio < -0.5:  # Very poor risk-adjusted returns
                return True, f"Poor Sharpe ratio: {metrics.sharpe_ratio:.2f}"
        
        return False, "Trading allowed"
    
    def update_positions_with_trailing_stops(self):
        """Update positions with trailing stop functionality"""
        for position in self.positions:
            if not position.get('trailing_stop_active', False):
                continue
                
            current_profit_pct = position.get('profit', 0) / (position.get('volume', 1) * position.get('open_price', 1) * 1000)
            
            # Check if profit reached 50% of take profit to activate trailing stop
            tp_pips = abs(position.get('take_profit', 0) - position.get('open_price', 0))
            sl_pips = abs(position.get('stop_loss', 0) - position.get('open_price', 0))
            
            if tp_pips > 0:
                profit_percentage = abs(position.get('current_price', 0) - position.get('open_price', 0)) / tp_pips
                
                if profit_percentage >= 0.5 and not position.get('breakeven_moved', False):
                    # Move stop loss to breakeven
                    position['stop_loss'] = position.get('open_price', 0)
                    position['breakeven_moved'] = True
                    logger.info(f"Moved stop loss to breakeven for {position.get('symbol', '')} position")
                
                elif profit_percentage >= 0.75:
                    # Trail stop loss closer
                    if position.get('type', '') == 'BUY':
                        new_sl = position.get('current_price', 0) - (sl_pips * 0.5)
                        if new_sl > position.get('stop_loss', 0):
                            position['stop_loss'] = new_sl
                    else:
                        new_sl = position.get('current_price', 0) + (sl_pips * 0.5)
                        if new_sl < position.get('stop_loss', 0):
                            position['stop_loss'] = new_sl
    
    def calculate_fibonacci_levels(self, symbol: str, high: float, low: float) -> List[float]:
        """Calculate Fibonacci retracement levels"""
        price_range = high - low
        
        fibonacci_ratios = [0.236, 0.382, 0.500, 0.618, 0.786]
        fibonacci_levels = []
        
        for ratio in fibonacci_ratios:
            level = high - (price_range * ratio)
            fibonacci_levels.append(level)
        
        return fibonacci_levels
    
    def find_support_resistance_levels(self, df: pd.DataFrame) -> Tuple[float, float]:
        """Find key support and resistance levels"""
        high_prices = df['high'].tail(50)
        low_prices = df['low'].tail(50)
        
        # Use quantiles to find support and resistance
        resistance = high_prices.quantile(0.95)
        support = low_prices.quantile(0.05)
        
        return support, resistance
    
    def update_positions(self):
        """Update all open positions with current prices and P&L"""
        for position in self.positions:
            market_data = self.get_market_data(position['symbol'])
            
            if position['type'] == "BUY":
                position['current_price'] = market_data.bid
                position['profit'] = (position['current_price'] - position['open_price']) * position['volume'] * 100000
            else:
                position['current_price'] = market_data.ask
                position['profit'] = (position['open_price'] - position['current_price']) * position['volume'] * 100000
            
            # Check for stop loss or take profit
            should_close = False
            if position['type'] == "BUY":
                if position['current_price'] <= position['stop_loss'] or position['current_price'] >= position['take_profit']:
                    should_close = True
            else:
                if position['current_price'] >= position['stop_loss'] or position['current_price'] <= position['take_profit']:
                    should_close = True
            
            if should_close:
                # Mark for closure (will be handled by the main server)
                position['should_close'] = True