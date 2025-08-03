"""
Auto-Trading Engine - Sistema de Gestión Automática
Ejecuta y liquida trades automáticamente basado en probabilidades de éxito
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from pydantic import BaseModel
import numpy as np
from robot_config import config_manager
from advanced_trading_engine import AdvancedTradingEngine
from economic_intelligence import economic_engine

logger = logging.getLogger(__name__)

class TradeProbability(BaseModel):
    """Modelo para probabilidades de trading"""
    symbol: str
    success_probability: float  # 0-1
    confidence_level: str  # LOW, MEDIUM, HIGH, VERY_HIGH
    technical_score: float  # 0-1
    fundamental_score: float  # 0-1
    market_conditions_score: float  # 0-1
    risk_score: float  # 0-1
    overall_score: float  # 0-1
    recommendation: str  # NO_TRADE, WAIT, TRADE, STRONG_TRADE
    reasons: List[str] = []

class AutoTradingStatus(BaseModel):
    """Estado del sistema de auto-trading"""
    is_active: bool = False
    last_analysis: Optional[datetime] = None
    total_auto_trades: int = 0
    successful_auto_trades: int = 0
    auto_win_rate: float = 0.0
    current_evaluations: Dict[str, TradeProbability] = {}
    next_evaluation: Optional[datetime] = None

class AutoTradingEngine:
    """Motor de auto-trading inteligente"""
    
    def __init__(self, trading_engine: AdvancedTradingEngine):
        self.trading_engine = trading_engine
        self.is_active = False
        self.status = AutoTradingStatus()
        self.evaluation_interval = 60  # Evaluar cada 60 segundos
        self.last_evaluation = None
        
        # Configuración de probabilidades
        self.min_probability_to_trade = 0.70  # 70% mínimo para ejecutar
        self.min_probability_to_hold = 0.40   # 40% mínimo para mantener posición
        self.max_positions_auto = 2           # Máximo 2 posiciones automáticas
        
        # Historial de trades automáticos
        self.auto_trades_history = []
        
    def start_auto_trading(self):
        """Iniciar el sistema de auto-trading"""
        self.is_active = True
        self.status.is_active = True
        logger.info("🤖 Auto-Trading Engine ACTIVATED")
        
    def stop_auto_trading(self):
        """Detener el sistema de auto-trading"""
        self.is_active = False
        self.status.is_active = False
        logger.info("🛑 Auto-Trading Engine DEACTIVATED")
        
    def calculate_technical_probability(self, indicators, signal, conditions) -> Tuple[float, List[str]]:
        """Calcular probabilidad basada en análisis técnico"""
        score = 0.0
        reasons = []
        
        # Evaluación de RSI
        rsi = indicators.rsi
        if 30 <= rsi <= 70:  # Zona neutral
            score += 0.2
            reasons.append(f"RSI neutral ({rsi:.1f})")
        elif rsi < 30 or rsi > 70:  # Zonas extremas
            score += 0.3
            reasons.append(f"RSI extreme zone ({rsi:.1f})")
        
        # Evaluación de tendencia
        if indicators.trend_direction != "SIDEWAYS":
            score += 0.2
            if indicators.trend_strength > 0.6:
                score += 0.1
                reasons.append(f"Strong {indicators.trend_direction.lower()} trend")
            else:
                reasons.append(f"Weak {indicators.trend_direction.lower()} trend")
        
        # Evaluación de MACD
        if abs(indicators.macd_histogram) > 0.0001:
            score += 0.15
            reasons.append("MACD momentum confirmed")
        
        # Evaluación de volatilidad
        if indicators.volatility_regime == "NORMAL":
            score += 0.15
            reasons.append("Normal volatility regime")
        elif indicators.volatility_regime == "LOW":
            score += 0.05
            reasons.append("Low volatility")
        
        # Evaluación de volumen
        if indicators.volume_confirmation:
            score += 0.1
            reasons.append("Volume confirmation")
        
        # Evaluación de condiciones generales
        if conditions.overall_condition in ["EXCELLENT", "GOOD"]:
            score += 0.2
            reasons.append(f"Market conditions: {conditions.overall_condition}")
        elif conditions.overall_condition == "MODERATE":
            score += 0.1
            reasons.append("Moderate market conditions")
        
        # Bonus por confluencia de señales
        if signal.confidence > 0.6:
            score += 0.1
            reasons.append(f"High signal confidence ({signal.confidence:.1%})")
        
        return min(1.0, score), reasons
    
    def calculate_fundamental_probability(self, fundamental_analysis) -> Tuple[float, List[str]]:
        """Calcular probabilidad basada en análisis fundamental"""
        if not fundamental_analysis:
            return 0.5, ["No fundamental data"]
            
        score = 0.0
        reasons = []
        
        # Evaluación del sesgo fundamental
        if fundamental_analysis.overall_bias != "NEUTRAL":
            score += 0.3
            if fundamental_analysis.confidence > 0.6:
                score += 0.2
                reasons.append(f"Strong {fundamental_analysis.overall_bias.lower()} bias")
            else:
                reasons.append(f"Weak {fundamental_analysis.overall_bias.lower()} bias")
        
        # Evaluación del riesgo de noticias
        if fundamental_analysis.news_risk_level == "LOW":
            score += 0.2
            reasons.append("Low news risk")
        elif fundamental_analysis.news_risk_level == "MEDIUM":
            score += 0.1
            reasons.append("Medium news risk")
        else:
            reasons.append("High news risk")
        
        # Evaluación de eventos económicos
        high_impact_events = len([e for e in fundamental_analysis.upcoming_events if e.importance == "HIGH"])
        if high_impact_events == 0:
            score += 0.2
            reasons.append("No high-impact events")
        elif high_impact_events == 1:
            score += 0.1
            reasons.append("One high-impact event")
        else:
            reasons.append(f"{high_impact_events} high-impact events")
        
        # Evaluación de diferenciales de tipos
        rate_diff = abs(fundamental_analysis.interest_rate_differential)
        if rate_diff > 1.0:  # Diferencia significativa
            score += 0.15
            reasons.append(f"Significant rate differential ({rate_diff:.2f}%)")
        elif rate_diff > 0.5:
            score += 0.1
            reasons.append(f"Moderate rate differential ({rate_diff:.2f}%)")
        
        # Bonus por alineación con análisis técnico
        if not fundamental_analysis.should_avoid_trading:
            score += 0.15
            reasons.append("No fundamental restrictions")
        
        return min(1.0, score), reasons
    
    def calculate_market_conditions_probability(self, conditions, trading_status) -> Tuple[float, List[str]]:
        """Calcular probabilidad basada en condiciones del mercado"""
        score = 0.0
        reasons = []
        
        # Evaluación de horarios de trading
        if conditions.time_window_open:
            score += 0.3
            reasons.append("Trading session active")
        else:
            reasons.append("Outside trading hours")
        
        # Evaluación de restricciones de noticias
        if not conditions.news_restriction:
            score += 0.2
            reasons.append("No news restrictions")
        else:
            reasons.append("News event restriction active")
        
        # Evaluación de volatilidad del mercado
        if conditions.volatility_suitable:
            score += 0.2
            reasons.append("Suitable volatility")
        else:
            reasons.append("Unsuitable volatility")
        
        # Evaluación del estado del sistema
        if trading_status.trading_allowed:
            score += 0.3
            reasons.append("System allows trading")
        else:
            reasons.append(f"Trading blocked: {trading_status.reason}")
        
        return min(1.0, score), reasons
    
    def calculate_risk_probability(self, risk_metrics, positions_count) -> Tuple[float, List[str]]:
        """Calcular probabilidad basada en gestión de riesgo"""
        score = 1.0  # Empezar con score máximo
        reasons = []
        
        # Evaluación de drawdown
        if risk_metrics.current_drawdown > 7:
            score -= 0.4
            reasons.append(f"High drawdown ({risk_metrics.current_drawdown:.1f}%)")
        elif risk_metrics.current_drawdown > 4:
            score -= 0.2
            reasons.append(f"Moderate drawdown ({risk_metrics.current_drawdown:.1f}%)")
        else:
            reasons.append("Low drawdown")
        
        # Evaluación de P&L diario
        daily_loss_pct = abs(risk_metrics.daily_pnl_percentage)
        if daily_loss_pct > 3:
            score -= 0.3
            reasons.append(f"High daily loss ({daily_loss_pct:.1f}%)")
        elif daily_loss_pct > 1:
            score -= 0.1
            reasons.append(f"Moderate daily loss ({daily_loss_pct:.1f}%)")
        else:
            reasons.append("Acceptable daily P&L")
        
        # Evaluación de número de posiciones
        if positions_count >= self.max_positions_auto:
            score -= 0.5
            reasons.append(f"Maximum auto positions reached ({positions_count})")
        elif positions_count >= 2:
            score -= 0.2
            reasons.append(f"Multiple positions open ({positions_count})")
        else:
            reasons.append("Low position count")
        
        # Evaluación de score de riesgo general
        if risk_metrics.overall_risk_score > 7:
            score -= 0.3
            reasons.append(f"High risk score ({risk_metrics.overall_risk_score})")
        elif risk_metrics.overall_risk_score > 4:
            score -= 0.1
            reasons.append(f"Moderate risk score ({risk_metrics.overall_risk_score})")
        
        return max(0.0, score), reasons
    
    async def calculate_trade_probability(self, symbol: str) -> TradeProbability:
        """Calcular probabilidad completa de éxito para un símbolo"""
        
        # Obtener todos los datos necesarios
        indicators = self.trading_engine.calculate_advanced_indicators(symbol)
        conditions = self.trading_engine.assess_market_conditions(indicators)
        signal = self.trading_engine.generate_advanced_signal(indicators, conditions)
        
        # Obtener análisis fundamental si está habilitado
        config = config_manager.get_config()
        fundamental_analysis = None
        if config.enable_fundamental_analysis:
            await economic_engine.initialize()
            try:
                fundamental_analysis = await economic_engine.analyze_fundamental_data(symbol)
            finally:
                await economic_engine.close()
        
        # Obtener métricas de riesgo y estado
        # Create a simple risk metrics object from trading engine attributes
        class RiskMetrics:
            def __init__(self, engine):
                self.daily_pnl = engine.daily_pnl
                self.daily_pnl_percentage = (engine.daily_pnl / engine.account_balance) * 100
                self.current_drawdown = engine.current_drawdown
                self.overall_risk_score = max(1, min(10, int(
                    abs(self.daily_pnl_percentage) * 2 + 
                    self.current_drawdown / 2 + 
                    len(engine.positions)
                )))
        
        # Create a simple trading status object from should_stop_trading result
        class TradingStatus:
            def __init__(self, should_stop_result):
                should_stop, reason = should_stop_result
                self.trading_allowed = not should_stop
                self.reason = reason
        
        risk_metrics = RiskMetrics(self.trading_engine)
        trading_status = TradingStatus(self.trading_engine.should_stop_trading())
        positions_count = len([p for p in self.trading_engine.positions if p.get('auto_trade', False)])
        
        # Calcular probabilidades por categoría
        technical_prob, technical_reasons = self.calculate_technical_probability(indicators, signal, conditions)
        fundamental_prob, fundamental_reasons = self.calculate_fundamental_probability(fundamental_analysis)
        market_prob, market_reasons = self.calculate_market_conditions_probability(conditions, trading_status)
        risk_prob, risk_reasons = self.calculate_risk_probability(risk_metrics, positions_count)
        
        # Calcular probabilidad general (weighted average)
        weights = {
            'technical': 0.35,
            'fundamental': 0.25 if config.enable_fundamental_analysis else 0,
            'market': 0.25,
            'risk': 0.40
        }
        
        # Normalizar pesos si fundamental está deshabilitado
        if not config.enable_fundamental_analysis:
            weights['technical'] = 0.40
            weights['market'] = 0.30
            weights['risk'] = 0.30
        
        overall_score = (
            technical_prob * weights['technical'] +
            fundamental_prob * weights['fundamental'] +
            market_prob * weights['market'] +
            risk_prob * weights['risk']
        )
        
        # Ensure probability doesn't exceed 1.0 (clamp result)
        overall_score = min(1.0, overall_score)
        
        # Determinar nivel de confianza
        if overall_score >= 0.80:
            confidence_level = "VERY_HIGH"
            recommendation = "STRONG_TRADE"
        elif overall_score >= 0.70:
            confidence_level = "HIGH" 
            recommendation = "TRADE"
        elif overall_score >= 0.50:
            confidence_level = "MEDIUM"
            recommendation = "WAIT"
        else:
            confidence_level = "LOW"
            recommendation = "NO_TRADE"
        
        # Recopilar todas las razones
        all_reasons = []
        all_reasons.extend([f"Technical: {r}" for r in technical_reasons])
        if config.enable_fundamental_analysis:
            all_reasons.extend([f"Fundamental: {r}" for r in fundamental_reasons])
        all_reasons.extend([f"Market: {r}" for r in market_reasons])
        all_reasons.extend([f"Risk: {r}" for r in risk_reasons])
        
        return TradeProbability(
            symbol=symbol,
            success_probability=overall_score,
            confidence_level=confidence_level,
            technical_score=technical_prob,
            fundamental_score=fundamental_prob,
            market_conditions_score=market_prob,
            risk_score=risk_prob,
            overall_score=overall_score,
            recommendation=recommendation,
            reasons=all_reasons[:10]  # Limitar a 10 razones principales
        )
    
    async def should_close_position(self, position: dict) -> Tuple[bool, str]:
        """Determinar si se debe cerrar una posición automáticamente"""
        
        # Calcular probabilidad actual para el símbolo
        probability = await self.calculate_trade_probability(position['symbol'])
        
        # Cerrar si la probabilidad baja del umbral mínimo
        if probability.success_probability < self.min_probability_to_hold:
            return True, f"Probability dropped to {probability.success_probability:.1%}"
        
        # Cerrar si hay cambios fundamentales negativos
        if probability.recommendation == "NO_TRADE":
            return True, "Market conditions deteriorated significantly"
        
        # Cerrar si la posición está en profit y las condiciones se debilitan
        if position.get('profit', 0) > 0 and probability.success_probability < 0.60:
            return True, "Taking profit as conditions weaken"
        
        # Cerrar si hay eventos de alto impacto próximos
        config = config_manager.get_config()
        if config.enable_fundamental_analysis:
            await economic_engine.initialize()
            try:
                fundamental = await economic_engine.analyze_fundamental_data(position['symbol'])
                high_impact_soon = any(
                    event.importance == "HIGH" and 
                    (event.datetime - datetime.now()).total_seconds() < 3600  # 1 hora
                    for event in fundamental.upcoming_events
                )
                if high_impact_soon:
                    return True, "High impact event approaching"
            finally:
                await economic_engine.close()
        
        return False, "Hold position"
    
    async def auto_trade_cycle(self):
        """Ciclo principal de auto-trading"""
        if not self.is_active:
            return
            
        logger.info("🔄 Running auto-trading analysis cycle...")
        
        try:
            # Evaluar todos los símbolos
            trading_pairs = ["USDJPY", "EURUSD", "GBPUSD"]
            evaluations = {}
            
            for symbol in trading_pairs:
                probability = await self.calculate_trade_probability(symbol)
                evaluations[symbol] = probability
                
                logger.info(f"📊 {symbol}: {probability.success_probability:.1%} probability ({probability.recommendation})")
            
            # Actualizar estado
            self.status.current_evaluations = evaluations
            self.status.last_analysis = datetime.now()
            self.status.next_evaluation = datetime.now() + timedelta(seconds=self.evaluation_interval)
            
            # Ejecutar trades automáticos
            await self.execute_auto_trades(evaluations)
            
            # Revisar posiciones existentes
            await self.review_auto_positions()
            
        except Exception as e:
            logger.error(f"❌ Error in auto-trading cycle: {e}")
    
    async def execute_auto_trades(self, evaluations: Dict[str, TradeProbability]):
        """Ejecutar trades automáticos basados en evaluaciones"""
        
        auto_positions_count = len([p for p in self.trading_engine.positions if p.get('auto_trade', False)])
        
        for symbol, probability in evaluations.items():
            # Solo ejecutar si la probabilidad es alta y no tenemos muchas posiciones
            if (probability.success_probability >= self.min_probability_to_trade and 
                probability.recommendation in ["TRADE", "STRONG_TRADE"] and
                auto_positions_count < self.max_positions_auto):
                
                # Verificar que no tengamos ya una posición en este símbolo
                existing_position = any(
                    p['symbol'] == symbol and p.get('auto_trade', False) 
                    for p in self.trading_engine.positions
                )
                
                if not existing_position:
                    await self.execute_auto_trade(symbol, probability)
                    auto_positions_count += 1
    
    def calculate_dynamic_leverage(self, probability: float, config) -> float:
        """Calculate dynamic leverage based on trade probability"""
        
        if not config.enable_dynamic_leverage:
            return config.manual_leverage
        
        # Base leverage is manual setting
        base_leverage = config.manual_leverage
        
        # Apply dynamic leverage based on probability thresholds
        if probability >= config.min_probability_for_ultra_high_leverage:  # Ultra high probability (98%+)
            dynamic_leverage = base_leverage * config.leverage_multiplier_ultra_high_prob
            # Use absolute max leverage for ultra high probability trades
            max_allowed = config.absolute_max_leverage
            logger.info(f"🚀🚀 ULTRA HIGH probability ({probability:.1%}) - Applying {config.leverage_multiplier_ultra_high_prob}x leverage multiplier (Max: {max_allowed}x)")
        elif probability >= 0.90:  # Very high probability (90%+)
            dynamic_leverage = base_leverage * config.leverage_multiplier_very_high_prob
            max_allowed = config.max_leverage
            logger.info(f"🚀 VERY HIGH probability ({probability:.1%}) - Applying {config.leverage_multiplier_very_high_prob}x leverage multiplier")
        elif probability >= config.min_probability_for_high_leverage:  # High probability (80%+)
            dynamic_leverage = base_leverage * config.leverage_multiplier_high_prob
            max_allowed = config.max_leverage
            logger.info(f"📈 HIGH probability ({probability:.1%}) - Applying {config.leverage_multiplier_high_prob}x leverage multiplier")
        else:
            # Normal probability - use base leverage
            dynamic_leverage = base_leverage
            max_allowed = config.max_leverage
            logger.info(f"📊 Normal probability ({probability:.1%}) - Using base leverage: {base_leverage}x")
        
        # Ensure we don't exceed the appropriate max leverage
        final_leverage = min(dynamic_leverage, max_allowed)
        
        if final_leverage != dynamic_leverage:
            logger.warning(f"⚠️ Leverage capped at maximum: {max_allowed}x (was {dynamic_leverage:.1f}x)")
        
        return final_leverage
    
    def calculate_leveraged_position_size(self, base_volume: float, leverage: float, 
                                        probability: float, risk_per_trade: float = 0.05) -> float:
        """Calculate position size with leverage and risk management"""
        
        # Apply leverage to base volume
        leveraged_volume = base_volume * leverage
        
        # Apply additional risk scaling based on probability
        if probability >= 0.85:  # Very confident trades
            risk_multiplier = 1.2  # Increase risk slightly for very confident trades
        elif probability >= 0.75:  # Confident trades
            risk_multiplier = 1.1  # Slight increase in risk
        elif probability < 0.65:  # Lower confidence trades
            risk_multiplier = 0.8  # Reduce risk for uncertain trades
        else:
            risk_multiplier = 1.0  # Normal risk
        
        # Calculate final volume with risk scaling
        final_volume = leveraged_volume * risk_multiplier
        
        # Ensure we stay within risk limits
        max_volume_for_risk = (self.trading_engine.account_balance * risk_per_trade) / 1000
        final_volume = min(final_volume, max_volume_for_risk)
        
        # Ensure minimum and maximum bounds
        final_volume = max(0.01, min(final_volume, 2.0))  # Min 0.01, Max 2.0 lots
        
        logger.info(f"💰 Position sizing: Base: {base_volume:.2f} → Leveraged: {leveraged_volume:.2f} → Final: {final_volume:.2f} (Risk: {risk_multiplier:.1f}x)")
        
        return final_volume

    async def execute_auto_trade(self, symbol: str, probability: TradeProbability):
        """Ejecutar un trade automático with dynamic leverage"""
        try:
            logger.info(f"🚀 AUTO-EXECUTING trade for {symbol} (Probability: {probability.success_probability:.1%})")
            
            # Get configuration for leverage settings
            config = config_manager.get_config()
            
            # Calculate dynamic leverage based on probability
            leverage = self.calculate_dynamic_leverage(probability.success_probability, config)
            logger.info(f"📊 Using leverage: {leverage:.1f}x for {symbol}")
            
            # Obtener señal técnica para determinar dirección
            indicators = self.trading_engine.calculate_advanced_indicators(symbol)
            conditions = self.trading_engine.assess_market_conditions(indicators)
            signal = self.trading_engine.generate_advanced_signal(indicators, conditions)
            
            # Determinar dirección del trade
            if signal.signal == "HOLD":
                # Usar RSI para determinar dirección si la señal es HOLD
                trade_direction = "BUY" if indicators.rsi < 50 else "SELL"
            else:
                trade_direction = signal.signal
            
            # Crear posición automática (similar a la lógica del servidor pero automática)
            market_data = self.trading_engine.get_market_data(symbol)
            
            # Calculate leveraged position size
            base_volume = 0.05  # Conservative base volume for auto-trading
            volume = self.calculate_leveraged_position_size(
                base_volume, 
                leverage, 
                probability.success_probability,
                config.max_risk_per_trade
            )
            
            # Determinar precios
            if trade_direction == "BUY":
                open_price = market_data.ask
                current_price = market_data.ask
            else:
                open_price = market_data.bid
                current_price = market_data.bid
            
            # Calcular SL/TP ajustados por leverage (más conservadores con leverage alto)
            pip_value = 0.01 if symbol == "USDJPY" else 0.0001
            
            # Base SL/TP values
            base_sl_pips = 15  # Base stop loss
            base_tp_pips = 30  # Base take profit
            
            # Adjust SL/TP based on leverage (higher leverage = tighter stops)
            if leverage >= 50.0:  # Ultra high leverage (98%+ probability)
                sl_multiplier = 0.3  # Very tight stop loss for ultra high leverage
                tp_multiplier = 2.0  # Much wider take profit to account for extreme leverage
            elif leverage >= 10.0:  # Very high leverage
                sl_multiplier = 0.5  # Tight stop loss
                tp_multiplier = 1.8  # Wider take profit to account for higher risk
            elif leverage >= 5.0:  # High leverage
                sl_multiplier = 0.6  # Tighter stop loss
                tp_multiplier = 1.5  # Wider take profit to account for higher risk
            elif leverage >= 3.0:  # Medium leverage
                sl_multiplier = 0.8  # Slightly tighter stop loss
                tp_multiplier = 1.3  # Slightly wider take profit
            else:  # Normal leverage
                sl_multiplier = 1.0
                tp_multiplier = 1.0
            
            sl_pips = base_sl_pips * sl_multiplier
            tp_pips = base_tp_pips * tp_multiplier
            
            stop_distance = sl_pips * pip_value
            profit_distance = tp_pips * pip_value
            
            if trade_direction == "BUY":
                stop_loss = open_price - stop_distance
                take_profit = open_price + profit_distance
            else:
                stop_loss = open_price + stop_distance
                take_profit = open_price - profit_distance
            
            # Crear posición automática con información de leverage
            auto_position = {
                "id": f"AUTO_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{symbol}",
                "symbol": symbol,
                "type": trade_direction,
                "volume": volume,
                "open_price": open_price,
                "current_price": current_price,
                "profit": 0.0,
                "open_time": datetime.now(),
                "stop_loss": stop_loss,
                "take_profit": take_profit,
                "trailing_stop_active": True,  # Siempre activar trailing stop
                "breakeven_moved": False,
                "auto_trade": True,  # Marcar como trade automático
                "auto_probability": probability.success_probability,
                "auto_reasons": probability.reasons[:5],  # Top 5 razones
                "risk_reward_ratio": tp_pips / sl_pips,
                
                # Leverage information (NEW)
                "leverage_used": leverage,
                "base_volume": base_volume,
                "leveraged_volume": volume,
                "leverage_type": "DYNAMIC" if config.enable_dynamic_leverage else "MANUAL",
                "probability_tier": (
                    "ULTRA_HIGH" if probability.success_probability >= config.min_probability_for_ultra_high_leverage else
                    "VERY_HIGH" if probability.success_probability >= 0.90 else
                    "HIGH" if probability.success_probability >= config.min_probability_for_high_leverage else
                    "NORMAL"
                )
            }
            
            # Agregar a posiciones
            self.trading_engine.positions.append(auto_position)
            
            # Actualizar estadísticas
            self.status.total_auto_trades += 1
            self.auto_trades_history.append({
                "timestamp": datetime.now(),
                "symbol": symbol,
                "type": trade_direction,
                "probability": probability.success_probability,
                "volume": volume,
                "leverage": leverage,  # Store leverage info
                "position_id": auto_position["id"],
                "probability_tier": auto_position["probability_tier"]
            })
            
            logger.info(f"✅ AUTO-TRADE EXECUTED: {trade_direction} {symbol} @ {open_price} (Vol: {volume:.2f}, Leverage: {leverage:.1f}x)")
            
        except Exception as e:
            logger.error(f"❌ Error executing auto-trade for {symbol}: {e}")
    
    async def review_auto_positions(self):
        """Revisar posiciones automáticas para posible cierre"""
        auto_positions = [p for p in self.trading_engine.positions if p.get('auto_trade', False)]
        
        for position in auto_positions:
            should_close, reason = await self.should_close_position(position)
            
            if should_close:
                await self.close_auto_position(position, reason)
    
    async def close_auto_position(self, position: dict, reason: str):
        """Cerrar una posición automática"""
        try:
            logger.info(f"🔄 AUTO-CLOSING position {position['id']}: {reason}")
            
            # Actualizar profit final
            final_profit = position.get('profit', 0)
            self.trading_engine.account_balance += final_profit
            self.trading_engine.daily_pnl += final_profit
            
            # Actualizar estadísticas de éxito
            if final_profit > 0:
                self.status.successful_auto_trades += 1
            
            # Calcular win rate
            if self.status.total_auto_trades > 0:
                self.status.auto_win_rate = self.status.successful_auto_trades / self.status.total_auto_trades
            
            # Remover de posiciones
            self.trading_engine.positions.remove(position)
            
            # Actualizar historial
            for trade in self.auto_trades_history:
                if trade["position_id"] == position["id"]:
                    trade["closed_at"] = datetime.now()
                    trade["final_profit"] = final_profit
                    trade["close_reason"] = reason
                    break
            
            logger.info(f"✅ AUTO-POSITION CLOSED: {position['symbol']} - P&L: ${final_profit:.2f}")
            
        except Exception as e:
            logger.error(f"❌ Error closing auto-position {position['id']}: {e}")
    
    def get_auto_trading_status(self) -> AutoTradingStatus:
        """Obtener estado actual del auto-trading"""
        return self.status
    
    def get_auto_trades_history(self) -> List[dict]:
        """Obtener historial de trades automáticos"""
        return self.auto_trades_history[-20:]  # Últimos 20 trades

# Global auto-trading engine (se inicializará desde el servidor)
auto_trading_engine = None