"""
Trading Robot Configuration System
Allows real-time enabling/disabling of features to control complexity
"""

import os
from typing import Dict, Any
from pydantic import BaseModel
from pathlib import Path
from dotenv import load_dotenv
import json

class RobotConfig(BaseModel):
    """Configuration model for trading robot features"""
    
    # Core Technical Filters
    enable_ema_trend_filter: bool = True
    enable_atr_volatility_filter: bool = True
    enable_roc_momentum_filter: bool = True
    enable_volume_confirmation: bool = True
    
    # Time and News Management
    enable_time_windows: bool = True
    enable_news_pause: bool = True
    enable_close_market_avoidance: bool = True
    
    # Advanced Risk Management
    enable_trailing_stops: bool = True
    enable_dynamic_risk_sizing: bool = True
    enable_support_resistance: bool = True
    enable_fibonacci_levels: bool = True
    
    # Leverage Management (NEW)
    enable_dynamic_leverage: bool = True
    manual_leverage: float = 1.0  # Default 1:1 leverage
    max_leverage: float = 10.0  # Maximum allowed leverage
    min_probability_for_high_leverage: float = 0.80  # 80% probability needed for high leverage
    leverage_multiplier_high_prob: float = 3.0  # 3x leverage for high probability trades
    leverage_multiplier_very_high_prob: float = 5.0  # 5x leverage for very high probability trades (90%+)
    min_probability_for_ultra_high_leverage: float = 0.98  # 98% probability needed for ultra high leverage
    leverage_multiplier_ultra_high_prob: float = 50.0  # 50x leverage for ultra high probability trades (98%+)
    absolute_max_leverage: float = 400.0  # Absolute maximum leverage cap (for 98%+ probability)
    
    # Intelligence Systems
    enable_fundamental_analysis: bool = True
    enable_backtesting: bool = False
    
    # Risk Parameters (adjustable)
    max_risk_per_trade: float = 0.05
    daily_loss_limit: float = 0.05
    max_drawdown: float = 0.10
    max_positions: int = 3
    
    # Technical Parameters
    ema_period: int = 200
    atr_period: int = 14
    roc_period: int = 10
    volume_threshold: float = 1.2
    
    # Time Parameters
    news_pause_minutes: int = 30
    market_close_avoid_minutes: int = 30
    
    def to_dict(self):
        """Convert to dictionary"""
        return self.dict()
    
    def update_from_dict(self, config_dict: Dict[str, Any]):
        """Update configuration from dictionary"""
        for key, value in config_dict.items():
            if hasattr(self, key):
                setattr(self, key, value)

class ConfigManager:
    """Manages robot configuration with persistence"""
    
    def __init__(self):
        self.config_file = Path(__file__).parent / "robot_config.json"
        self.config = RobotConfig()
        self.load_from_env()
        self.load_from_file()
    
    def load_from_env(self):
        """Load initial configuration from environment variables"""
        load_dotenv()
        
        # Map environment variables to config
        env_mapping = {
            'ENABLE_EMA_TREND_FILTER': 'enable_ema_trend_filter',
            'ENABLE_ATR_VOLATILITY_FILTER': 'enable_atr_volatility_filter',
            'ENABLE_ROC_MOMENTUM_FILTER': 'enable_roc_momentum_filter',
            'ENABLE_VOLUME_CONFIRMATION': 'enable_volume_confirmation',
            'ENABLE_TIME_WINDOWS': 'enable_time_windows',
            'ENABLE_NEWS_PAUSE': 'enable_news_pause',
            'ENABLE_TRAILING_STOPS': 'enable_trailing_stops',
            'ENABLE_FUNDAMENTAL_ANALYSIS': 'enable_fundamental_analysis',
            'ENABLE_SUPPORT_RESISTANCE': 'enable_support_resistance',
            'ENABLE_FIBONACCI_LEVELS': 'enable_fibonacci_levels',
            'ENABLE_DYNAMIC_RISK_SIZING': 'enable_dynamic_risk_sizing',
            'ENABLE_BACKTESTING': 'enable_backtesting',
            'MAX_RISK_PER_TRADE': 'max_risk_per_trade',
            'DAILY_LOSS_LIMIT': 'daily_loss_limit',
            'MAX_DRAWDOWN': 'max_drawdown',
            'MAX_POSITIONS': 'max_positions',
            'EMA_TREND_PERIOD': 'ema_period',
            'ATR_PERIOD': 'atr_period',
            'ROC_PERIOD': 'roc_period',
            'VOLUME_CONFIRMATION_THRESHOLD': 'volume_threshold',
            'NEWS_PAUSE_MINUTES': 'news_pause_minutes',
            'NO_TRADE_BEFORE_CLOSE_MINUTES': 'market_close_avoid_minutes'
        }
        
        config_updates = {}
        for env_var, config_attr in env_mapping.items():
            env_value = os.environ.get(env_var)
            if env_value is not None:
                # Convert string to appropriate type
                if config_attr in ['enable_ema_trend_filter', 'enable_atr_volatility_filter', 
                                  'enable_roc_momentum_filter', 'enable_volume_confirmation',
                                  'enable_time_windows', 'enable_news_pause', 'enable_trailing_stops',
                                  'enable_fundamental_analysis', 'enable_support_resistance',
                                  'enable_fibonacci_levels', 'enable_dynamic_risk_sizing', 'enable_backtesting']:
                    config_updates[config_attr] = env_value.lower() == 'true'
                elif config_attr in ['max_positions', 'ema_period', 'atr_period', 'roc_period', 
                                   'news_pause_minutes', 'market_close_avoid_minutes']:
                    config_updates[config_attr] = int(env_value)
                elif config_attr in ['max_risk_per_trade', 'daily_loss_limit', 'max_drawdown', 'volume_threshold']:
                    config_updates[config_attr] = float(env_value)
        
        self.config.update_from_dict(config_updates)
    
    def load_from_file(self):
        """Load configuration from JSON file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                    self.config.update_from_dict(config_data)
            except Exception as e:
                print(f"Error loading config file: {e}")
    
    def save_to_file(self):
        """Save current configuration to JSON file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config.to_dict(), f, indent=2)
        except Exception as e:
            print(f"Error saving config file: {e}")
    
    def get_config(self) -> RobotConfig:
        """Get current configuration"""
        return self.config
    
    def update_config(self, updates: Dict[str, Any]) -> bool:
        """Update configuration with new values"""
        try:
            self.config.update_from_dict(updates)
            self.save_to_file()
            return True
        except Exception as e:
            print(f"Error updating config: {e}")
            return False
    
    def reset_to_defaults(self):
        """Reset configuration to defaults"""
        self.config = RobotConfig()
        self.save_to_file()
    
    def get_active_features(self) -> Dict[str, bool]:
        """Get list of currently active features"""
        return {
            "EMA Trend Filter": self.config.enable_ema_trend_filter,
            "ATR Volatility Filter": self.config.enable_atr_volatility_filter,
            "ROC Momentum Filter": self.config.enable_roc_momentum_filter,
            "Volume Confirmation": self.config.enable_volume_confirmation,
            "Time Windows": self.config.enable_time_windows,
            "News Pause": self.config.enable_news_pause,
            "Market Close Avoidance": self.config.enable_close_market_avoidance,
            "Trailing Stops": self.config.enable_trailing_stops,
            "Dynamic Risk Sizing": self.config.enable_dynamic_risk_sizing,
            "Support/Resistance": self.config.enable_support_resistance,
            "Fibonacci Levels": self.config.enable_fibonacci_levels,
            "Fundamental Analysis": self.config.enable_fundamental_analysis,
            "Backtesting": self.config.enable_backtesting
        }
    
    def get_feature_complexity_score(self) -> int:
        """Calculate complexity score based on active features (1-10)"""
        active_features = self.get_active_features()
        active_count = sum(active_features.values())
        total_features = len(active_features)
        
        # Calculate complexity score
        complexity = min(10, max(1, int((active_count / total_features) * 10)))
        return complexity
    
    def get_simple_preset(self) -> Dict[str, Any]:
        """Get simple trading configuration preset"""
        return {
            "enable_ema_trend_filter": True,
            "enable_atr_volatility_filter": False,
            "enable_roc_momentum_filter": False,
            "enable_volume_confirmation": True,
            "enable_time_windows": True,
            "enable_news_pause": False,
            "enable_close_market_avoidance": True,
            "enable_trailing_stops": True,
            "enable_dynamic_risk_sizing": False,
            "enable_support_resistance": False,
            "enable_fibonacci_levels": False,
            "enable_fundamental_analysis": False,
            "enable_backtesting": False
        }
    
    def get_advanced_preset(self) -> Dict[str, Any]:
        """Get advanced trading configuration preset"""
        return {
            "enable_ema_trend_filter": True,
            "enable_atr_volatility_filter": True,
            "enable_roc_momentum_filter": True,
            "enable_volume_confirmation": True,
            "enable_time_windows": True,
            "enable_news_pause": True,
            "enable_close_market_avoidance": True,
            "enable_trailing_stops": True,
            "enable_dynamic_risk_sizing": True,
            "enable_support_resistance": True,
            "enable_fibonacci_levels": True,
            "enable_fundamental_analysis": True,
            "enable_backtesting": False
        }
    
    def get_professional_preset(self) -> Dict[str, Any]:
        """Get professional trading configuration preset"""
        return {
            "enable_ema_trend_filter": True,
            "enable_atr_volatility_filter": True,
            "enable_roc_momentum_filter": True,
            "enable_volume_confirmation": True,
            "enable_time_windows": True,
            "enable_news_pause": True,
            "enable_close_market_avoidance": True,
            "enable_trailing_stops": True,
            "enable_dynamic_risk_sizing": True,
            "enable_support_resistance": True,
            "enable_fibonacci_levels": True,
            "enable_fundamental_analysis": True,
            "enable_backtesting": True
        }

# Global configuration manager
config_manager = ConfigManager()