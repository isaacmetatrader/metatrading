#!/usr/bin/env python3
"""
🚀 ADVANCED TRADING ROBOT v2.0 COMPREHENSIVE BACKEND TESTING 🚀
Tests all enhanced API endpoints, advanced features, and professional-grade functionality
"""

import requests
import sys
import json
from datetime import datetime
import time

class AdvancedTradingRobotTester:
    def __init__(self, base_url="https://1971245c-6298-493e-bf2d-c9e76f0f86cb.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.trading_pairs = ["USDJPY", "EURUSD", "GBPUSD"]
        self.position_ids = []  # Track created positions for cleanup

    def log_test(self, name, success, details=""):
        """Log test results with enhanced formatting"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def make_request(self, method, endpoint, data=None, expected_status=200):
        """Make HTTP request and return response"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=15)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=15)
            else:
                return None, f"Unsupported method: {method}"
            
            success = response.status_code == expected_status
            return response, "" if success else f"Expected {expected_status}, got {response.status_code}"
            
        except requests.exceptions.RequestException as e:
            return None, f"Request failed: {str(e)}"

    def test_advanced_api_root(self):
        """Test Advanced API root endpoint with v2.0 features"""
        response, error = self.make_request('GET', '')
        if response and response.status_code == 200:
            data = response.json()
            
            # Check for v2.0 specific fields
            required_fields = ["message", "status", "version", "features"]
            success = all(field in data for field in required_fields)
            
            if success:
                version = data.get('version', '')
                features = data.get('features', [])
                
                # Validate version is 2.0.0
                if version != "2.0.0":
                    success = False
                    details = f"- Expected v2.0.0, got {version}"
                else:
                    # Check for advanced features
                    expected_features = [
                        "EMA 200 Trend Filter",
                        "ATR Volatility Analysis", 
                        "ROC Momentum Filter",
                        "Volume Confirmation",
                        "Dynamic Risk Management"
                    ]
                    
                    missing_features = [f for f in expected_features if f not in features]
                    if missing_features:
                        success = False
                        details = f"- Missing features: {missing_features}"
                    else:
                        details = f"- v{version} with {len(features)} advanced features"
            else:
                details = f"- Missing required fields: {[f for f in required_fields if f not in data]}"
            
            return self.log_test("Advanced API Root (v2.0)", success, details)
        return self.log_test("Advanced API Root (v2.0)", False, f"- {error}")

    def test_enhanced_market_data(self):
        """Test enhanced market data with volatility analysis"""
        all_success = True
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'market/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                # Enhanced fields for v2.0
                required_fields = [
                    'symbol', 'bid', 'ask', 'spread', 'timestamp', 'volume',
                    'price_change_24h', 'price_change_percentage', 'volatility_rank'
                ]
                success = all(field in data for field in required_fields)
                
                if success:
                    volatility_rank = data.get('volatility_rank', '')
                    price_change_pct = data.get('price_change_percentage', 0)
                    
                    # Validate volatility rank
                    if volatility_rank not in ['LOW', 'NORMAL', 'HIGH']:
                        success = False
                        details = f"- Invalid volatility rank: {volatility_rank}"
                        all_success = False
                    else:
                        details = f"- {symbol}: Volatility={volatility_rank}, Change={price_change_pct:.2f}%"
                else:
                    details = f"- Missing enhanced fields"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Enhanced Market Data ({symbol})", success, details)
        
        return all_success

    def test_advanced_indicators(self):
        """Test advanced technical indicators with EMA, ATR, ROC"""
        all_success = True
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'indicators/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                # Advanced indicators for v2.0
                required_fields = [
                    'symbol', 'rsi', 'ema_50', 'ema_200', 'trend_direction', 'trend_strength',
                    'atr', 'volatility_regime', 'momentum_score', 'volume_confirmation'
                ]
                success = all(field in data for field in required_fields)
                
                if success:
                    trend_direction = data.get('trend_direction', '')
                    volatility_regime = data.get('volatility_regime', '')
                    momentum_score = data.get('momentum_score', 0)
                    volume_confirmation = data.get('volume_confirmation', False)
                    
                    # Validate trend direction
                    if trend_direction not in ['BULLISH', 'BEARISH', 'SIDEWAYS']:
                        success = False
                        details = f"- Invalid trend direction: {trend_direction}"
                        all_success = False
                    # Validate volatility regime
                    elif volatility_regime not in ['LOW', 'NORMAL', 'HIGH']:
                        success = False
                        details = f"- Invalid volatility regime: {volatility_regime}"
                        all_success = False
                    # Validate momentum score range (-1 to 1)
                    elif not (-1 <= momentum_score <= 1):
                        success = False
                        details = f"- Invalid momentum score: {momentum_score}"
                        all_success = False
                    else:
                        details = f"- {symbol}: Trend={trend_direction}, ATR={volatility_regime}, ROC={momentum_score:.2f}, Vol={'✅' if volume_confirmation else '❌'}"
                else:
                    details = f"- Missing advanced indicator fields"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Advanced Indicators ({symbol})", success, details)
        
        return all_success

    def test_market_conditions_assessment(self):
        """Test comprehensive market conditions assessment"""
        all_success = True
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'market-conditions/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                # Market conditions fields
                required_fields = [
                    'overall_condition', 'is_trending', 'volatility_suitable',
                    'time_window_open', 'news_restriction', 'volume_adequate', 'market_structure_favorable'
                ]
                success = all(field in data for field in required_fields)
                
                if success:
                    overall_condition = data.get('overall_condition', '')
                    
                    # Validate overall condition
                    if overall_condition not in ['EXCELLENT', 'GOOD', 'MODERATE', 'POOR']:
                        success = False
                        details = f"- Invalid overall condition: {overall_condition}"
                        all_success = False
                    else:
                        # Count positive factors
                        factors = [
                            data.get('is_trending', False),
                            data.get('volatility_suitable', False),
                            data.get('time_window_open', False),
                            not data.get('news_restriction', True),
                            data.get('volume_adequate', False),
                            data.get('structure_clear', False)
                        ]
                        positive_factors = sum(factors)
                        details = f"- {symbol}: {overall_condition} ({positive_factors}/6 factors positive)"
                else:
                    details = f"- Missing market condition fields"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Market Conditions ({symbol})", success, details)
        
        return all_success

    def test_advanced_signals(self):
        """Test advanced trading signals with confidence and reasons"""
        all_success = True
        signal_counts = {"BUY": 0, "SELL": 0, "HOLD": 0}
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'signal/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                # Advanced signal fields
                required_fields = [
                    'symbol', 'signal', 'confidence', 'entry_reasons', 'warning_flags',
                    'stop_loss_pips', 'take_profit_pips', 'position_size_multiplier'
                ]
                success = all(field in data for field in required_fields)
                
                if success:
                    signal = data.get('signal', '')
                    confidence = data.get('confidence', 0)
                    entry_reasons = data.get('entry_reasons', [])
                    warning_flags = data.get('warning_flags', [])
                    
                    signal_counts[signal] = signal_counts.get(signal, 0) + 1
                    
                    # Validate signal and confidence
                    if signal not in ['BUY', 'SELL', 'HOLD']:
                        success = False
                        details = f"- Invalid signal: {signal}"
                        all_success = False
                    elif not (0 <= confidence <= 1):
                        success = False
                        details = f"- Invalid confidence: {confidence}"
                        all_success = False
                    else:
                        details = f"- {symbol}: {signal} (Conf: {confidence:.2f}, Reasons: {len(entry_reasons)}, Warnings: {len(warning_flags)})"
                else:
                    details = f"- Missing advanced signal fields"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Advanced Signal ({symbol})", success, details)
        
        # Log signal distribution
        print(f"📊 Advanced Signal Distribution: BUY={signal_counts['BUY']}, SELL={signal_counts['SELL']}, HOLD={signal_counts['HOLD']}")
        return all_success

    def test_trading_status(self):
        """Test comprehensive trading status"""
        response, error = self.make_request('GET', 'trading-status')
        if response and response.status_code == 200:
            data = response.json()
            
            required_fields = [
                'system_status', 'trading_allowed', 'session_active', 'news_pause',
                'drawdown_limit_hit', 'daily_limit_hit', 'reason'
            ]
            success = all(field in data for field in required_fields)
            
            if success:
                system_status = data.get('system_status', '')
                trading_allowed = data.get('trading_allowed', False)
                session_active = data.get('session_active', False)
                reason = data.get('reason', '')
                
                # Validate system status
                if system_status not in ['ACTIVE', 'PAUSED', 'STOPPED']:
                    success = False
                    details = f"- Invalid system status: {system_status}"
                else:
                    details = f"- Status: {system_status}, Trading: {'✅' if trading_allowed else '❌'}, Session: {'✅' if session_active else '❌'}"
                    if reason:
                        details += f", Reason: {reason}"
            else:
                details = f"- Missing trading status fields"
            
            return self.log_test("Trading Status", success, details)
        return self.log_test("Trading Status", False, f"- {error}")

    def test_performance_metrics(self):
        """Test comprehensive performance metrics"""
        response, error = self.make_request('GET', 'performance')
        if response and response.status_code == 200:
            data = response.json()
            
            required_fields = [
                'total_trades', 'winning_trades', 'losing_trades', 'win_rate',
                'profit_factor', 'sharpe_ratio', 'total_return', 'average_win', 'average_loss'
            ]
            success = all(field in data for field in required_fields)
            
            if success:
                total_trades = data.get('total_trades', 0)
                win_rate = data.get('win_rate', 0)
                profit_factor = data.get('profit_factor', 0)
                sharpe_ratio = data.get('sharpe_ratio', 0)
                
                # Validate metrics ranges
                if not (0 <= win_rate <= 1):
                    success = False
                    details = f"- Invalid win rate: {win_rate}"
                elif profit_factor < 0:
                    success = False
                    details = f"- Invalid profit factor: {profit_factor}"
                else:
                    details = f"- Trades: {total_trades}, Win Rate: {win_rate:.1%}, PF: {profit_factor:.2f}, Sharpe: {sharpe_ratio:.2f}"
            else:
                details = f"- Missing performance metric fields"
            
            return self.log_test("Performance Metrics", success, details)
        return self.log_test("Performance Metrics", False, f"- {error}")

    def test_enhanced_risk_metrics(self):
        """Test enhanced risk management metrics"""
        response, error = self.make_request('GET', 'risk')
        if response and response.status_code == 200:
            data = response.json()
            
            # Enhanced risk fields for v2.0
            required_fields = [
                'daily_pnl', 'daily_pnl_percentage', 'total_positions', 'risk_per_trade',
                'can_trade', 'current_drawdown', 'max_drawdown', 'drawdown_status',
                'trading_session_active', 'news_restriction_active', 'volatility_condition',
                'overall_risk_score'
            ]
            success = all(field in data for field in required_fields)
            
            if success:
                drawdown_status = data.get('drawdown_status', '')
                risk_score = data.get('overall_risk_score', 0)
                volatility_condition = data.get('volatility_condition', '')
                
                # Validate enhanced fields
                if drawdown_status not in ['OK', 'WARNING', 'CRITICAL']:
                    success = False
                    details = f"- Invalid drawdown status: {drawdown_status}"
                elif not (1 <= risk_score <= 10):
                    success = False
                    details = f"- Invalid risk score: {risk_score}"
                else:
                    session_active = data.get('trading_session_active', False)
                    news_restriction = data.get('news_restriction_active', False)
                    details = f"- Risk Score: {risk_score}/10, DD: {drawdown_status}, Session: {'✅' if session_active else '❌'}, News: {'🚫' if news_restriction else '✅'}"
            else:
                details = f"- Missing enhanced risk fields"
            
            return self.log_test("Enhanced Risk Metrics", success, details)
        return self.log_test("Enhanced Risk Metrics", False, f"- {error}")

    def test_enhanced_positions(self):
        """Test enhanced position information"""
        response, error = self.make_request('GET', 'positions')
        if response and response.status_code == 200:
            data = response.json()
            success = isinstance(data, list)
            
            if success and len(data) > 0:
                # Check first position for enhanced fields
                position = data[0]
                enhanced_fields = [
                    'trailing_stop_active', 'breakeven_moved', 'atr_at_entry', 'risk_reward_ratio'
                ]
                
                has_enhanced_fields = all(field in position for field in enhanced_fields)
                if has_enhanced_fields:
                    details = f"- Found {len(data)} enhanced positions with ATR-based metrics"
                    # Store position IDs for later testing
                    for pos in data:
                        if 'id' in pos:
                            self.position_ids.append(pos['id'])
                else:
                    success = False
                    details = f"- Positions missing enhanced fields"
            else:
                details = f"- Found {len(data)} open positions"
            
            return self.log_test("Enhanced Positions", success, details)
        return self.log_test("Enhanced Positions", False, f"- {error}")

    def test_advanced_trade_execution(self):
        """Test advanced trade execution with detailed analysis"""
        symbol = self.trading_pairs[0]  # Test with USDJPY
        
        # Test forced trade execution to get detailed analysis
        response, error = self.make_request('POST', f'trade/{symbol}?force=true')
        if response and response.status_code == 200:
            data = response.json()
            success = data.get('success', False)
            
            if success:
                position = data.get('position', {})
                signal_analysis = data.get('signal_analysis', {})
                
                # Check for enhanced trade data
                enhanced_fields = [
                    'atr_at_entry', 'risk_reward_ratio', 'signal_confidence', 'entry_reasons'
                ]
                has_enhanced_data = all(field in position for field in enhanced_fields)
                
                if has_enhanced_data and signal_analysis:
                    confidence = signal_analysis.get('confidence', 0)
                    entry_reasons = signal_analysis.get('entry_reasons', [])
                    warning_flags = signal_analysis.get('warning_flags', [])
                    
                    details = f"- Advanced trade: Conf={confidence:.2f}, Reasons={len(entry_reasons)}, Warnings={len(warning_flags)}, R:R={position.get('risk_reward_ratio', 0):.1f}"
                    
                    # Store position ID for cleanup
                    if 'id' in position:
                        self.position_ids.append(position['id'])
                else:
                    success = False
                    details = f"- Missing advanced trade analysis"
            else:
                message = data.get('message', 'Unknown error')
                details = f"- Trade blocked: {message}"
                
                # Check if we got signal details even on failure
                if 'signal_details' in data:
                    signal_details = data['signal_details']
                    details += f" (Conf: {signal_details.get('confidence', 0):.2f})"
        else:
            success = False
            details = f"- {error}"
        
        return self.log_test("Advanced Trade Execution", success, details)

    def test_account_info_enhanced(self):
        """Test enhanced account information"""
        response, error = self.make_request('GET', 'account')
        if response and response.status_code == 200:
            data = response.json()
            
            # Enhanced account fields for v2.0
            required_fields = [
                'login', 'balance', 'equity', 'margin', 'free_margin', 'profit', 'currency',
                'total_return_percentage', 'current_drawdown', 'max_drawdown_reached'
            ]
            success = all(field in data for field in required_fields)
            
            if success:
                balance = data.get('balance', 0)
                total_return = data.get('total_return_percentage', 0)
                current_dd = data.get('current_drawdown', 0)
                max_dd = data.get('max_drawdown_reached', 0)
                
                details = f"- Balance: ${balance:,.2f}, Return: {total_return:.2f}%, Current DD: {current_dd:.2f}%, Max DD: {max_dd:.2f}%"
            else:
                details = f"- Missing enhanced account fields"
            
            return self.log_test("Enhanced Account Info", success, details)
        return self.log_test("Enhanced Account Info", False, f"- {error}")

    def cleanup_positions(self):
        """Clean up any positions created during testing"""
        if not self.position_ids:
            return
        
        print(f"\n🧹 Cleaning up {len(self.position_ids)} test positions...")
        for position_id in self.position_ids[:]:
            response, error = self.make_request('POST', f'close/{position_id}')
            if response and response.status_code == 200:
                data = response.json()
                if data.get('success', False):
                    print(f"✅ Closed position {position_id[:8]}...")
                    self.position_ids.remove(position_id)
                else:
                    print(f"❌ Failed to close position {position_id[:8]}...")
            time.sleep(0.5)

    def run_comprehensive_tests(self):
        """Run comprehensive advanced test suite"""
        print("🚀 ADVANCED TRADING ROBOT v2.0 COMPREHENSIVE TESTING 🚀")
        print(f"🎯 Target URL: {self.base_url}")
        print("=" * 80)
        
        # Test Advanced API Root
        print("\n📡 Testing Advanced API v2.0...")
        self.test_advanced_api_root()
        
        # Test Enhanced Market Data
        print("\n📊 Testing Enhanced Market Data...")
        self.test_enhanced_market_data()
        
        # Test Advanced Technical Indicators
        print("\n📈 Testing Advanced Technical Indicators...")
        self.test_advanced_indicators()
        
        # Test Market Conditions Assessment
        print("\n🌍 Testing Market Conditions Assessment...")
        self.test_market_conditions_assessment()
        
        # Test Advanced Trading Signals
        print("\n🎯 Testing Advanced Trading Signals...")
        self.test_advanced_signals()
        
        # Test Trading Status
        print("\n⚡ Testing Trading Status...")
        self.test_trading_status()
        
        # Test Performance Metrics
        print("\n📊 Testing Performance Analytics...")
        self.test_performance_metrics()
        
        # Test Enhanced Risk Management
        print("\n🛡️ Testing Enhanced Risk Management...")
        self.test_enhanced_risk_metrics()
        
        # Test Enhanced Account Info
        print("\n💰 Testing Enhanced Account Information...")
        self.test_account_info_enhanced()
        
        # Test Enhanced Positions
        print("\n📋 Testing Enhanced Positions...")
        self.test_enhanced_positions()
        
        # Test Advanced Trade Execution
        print("\n🚀 Testing Advanced Trade Execution...")
        self.test_advanced_trade_execution()
        
        # Cleanup
        self.cleanup_positions()
        
        # Final Results
        print("\n" + "=" * 80)
        print(f"📊 ADVANCED TEST RESULTS: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL ADVANCED TESTS PASSED! Trading Robot v2.0 is working perfectly!")
            return 0
        else:
            failed = self.tests_run - self.tests_passed
            print(f"❌ {failed} advanced tests failed. Please review the issues above.")
            return 1

def main():
    """Main test execution"""
    tester = AdvancedTradingRobotTester()
    return tester.run_comprehensive_tests()

if __name__ == "__main__":
    sys.exit(main())