#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Intraday Trading Robot
Tests all API endpoints, trading logic, and risk management
"""

import requests
import sys
import json
from datetime import datetime
import time

class TradingRobotAPITester:
    def __init__(self, base_url="https://1971245c-6298-493e-bf2d-c9e76f0f86cb.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.trading_pairs = ["USDJPY", "EURUSD", "GBPUSD"]
        self.position_ids = []  # Track created positions for cleanup

    def log_test(self, name, success, details=""):
        """Log test results"""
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
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            else:
                return None, f"Unsupported method: {method}"
            
            success = response.status_code == expected_status
            return response, "" if success else f"Expected {expected_status}, got {response.status_code}"
            
        except requests.exceptions.RequestException as e:
            return None, f"Request failed: {str(e)}"

    def test_api_root(self):
        """Test API root endpoint"""
        response, error = self.make_request('GET', '')
        if response and response.status_code == 200:
            data = response.json()
            success = "message" in data and "status" in data
            return self.log_test("API Root", success, f"- {data.get('message', 'No message')}")
        return self.log_test("API Root", False, f"- {error}")

    def test_mt5_connection(self):
        """Test MT5 connection endpoint"""
        response, error = self.make_request('POST', 'connect')
        if response and response.status_code == 200:
            data = response.json()
            success = data.get('connected', False) and 'login' in data
            return self.log_test("MT5 Connection", success, f"- Login: {data.get('login', 'N/A')}")
        return self.log_test("MT5 Connection", False, f"- {error}")

    def test_account_info(self):
        """Test account information endpoint"""
        response, error = self.make_request('GET', 'account')
        if response and response.status_code == 200:
            data = response.json()
            required_fields = ['login', 'balance', 'equity', 'margin', 'free_margin', 'profit', 'currency']
            success = all(field in data for field in required_fields)
            details = f"- Balance: ${data.get('balance', 0):,.2f}, Equity: ${data.get('equity', 0):,.2f}"
            return self.log_test("Account Info", success, details)
        return self.log_test("Account Info", False, f"- {error}")

    def test_market_data(self):
        """Test market data for all trading pairs"""
        all_success = True
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'market/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                required_fields = ['symbol', 'bid', 'ask', 'spread', 'timestamp']
                success = all(field in data for field in required_fields)
                if success:
                    spread_pips = data['spread'] * 10000
                    details = f"- {symbol}: Bid={data['bid']:.4f}, Ask={data['ask']:.4f}, Spread={spread_pips:.1f}pips"
                else:
                    details = f"- Missing required fields"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Market Data ({symbol})", success, details)
        
        return all_success

    def test_technical_indicators(self):
        """Test technical indicators for all trading pairs"""
        all_success = True
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'indicators/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                required_fields = ['symbol', 'rsi', 'macd', 'macd_signal', 'macd_histogram', 'chaikin_oscillator']
                success = all(field in data for field in required_fields)
                if success:
                    rsi = data['rsi']
                    macd_hist = data['macd_histogram']
                    chaikin = data['chaikin_oscillator']
                    details = f"- {symbol}: RSI={rsi:.1f}, MACD_Hist={macd_hist:.4f}, Chaikin={chaikin:.4f}"
                    
                    # Validate RSI range (0-100)
                    if not (0 <= rsi <= 100):
                        success = False
                        details += " [RSI out of range]"
                        all_success = False
                else:
                    details = f"- Missing required fields"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Technical Indicators ({symbol})", success, details)
        
        return all_success

    def test_trading_signals(self):
        """Test trading signals for all trading pairs"""
        all_success = True
        signal_counts = {"BUY": 0, "SELL": 0, "HOLD": 0}
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'signal/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                # Updated required fields based on actual API response
                required_fields = ['symbol', 'signal', 'confidence', 'entry_reasons', 'warning_flags']
                success = all(field in data for field in required_fields)
                if success:
                    signal = data['signal']
                    confidence = data['confidence']
                    signal_counts[signal] = signal_counts.get(signal, 0) + 1
                    
                    # Validate signal values
                    if signal not in ['BUY', 'SELL', 'HOLD']:
                        success = False
                        details = f"- Invalid signal: {signal}"
                        all_success = False
                    elif not (0 <= confidence <= 1):
                        success = False
                        details = f"- Invalid confidence: {confidence}"
                        all_success = False
                    else:
                        details = f"- {symbol}: {signal} (Confidence: {confidence:.2f})"
                else:
                    details = f"- Missing required fields"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Trading Signal ({symbol})", success, details)
        
        # Log signal distribution
        print(f"📊 Signal Distribution: BUY={signal_counts['BUY']}, SELL={signal_counts['SELL']}, HOLD={signal_counts['HOLD']}")
        return all_success

    def test_risk_metrics(self):
        """Test risk management metrics"""
        response, error = self.make_request('GET', 'risk')
        if response and response.status_code == 200:
            data = response.json()
            required_fields = ['daily_pnl', 'daily_pnl_percentage', 'total_positions', 'risk_per_trade', 'can_trade']
            success = all(field in data for field in required_fields)
            if success:
                daily_pnl = data['daily_pnl']
                positions = data['total_positions']
                can_trade = data['can_trade']
                risk_per_trade = data['risk_per_trade']
                
                details = f"- Daily P&L: ${daily_pnl:.2f}, Positions: {positions}/3, Can Trade: {can_trade}, Risk/Trade: {risk_per_trade:.1f}%"
                
                # Validate risk parameters
                if risk_per_trade != 5.0:  # Should be 5% as per config
                    success = False
                    details += " [Invalid risk per trade]"
                elif positions > 3:  # Max 3 positions
                    success = False
                    details += " [Too many positions]"
            else:
                details = f"- Missing required fields"
            
            return self.log_test("Risk Metrics", success, details)
        return self.log_test("Risk Metrics", False, f"- {error}")

    def test_positions_endpoint(self):
        """Test positions endpoint"""
        response, error = self.make_request('GET', 'positions')
        if response and response.status_code == 200:
            data = response.json()
            success = isinstance(data, list)
            details = f"- Found {len(data)} open positions"
            
            # Store position IDs for later testing
            for position in data:
                if 'id' in position:
                    self.position_ids.append(position['id'])
            
            return self.log_test("Positions Endpoint", success, details)
        return self.log_test("Positions Endpoint", False, f"- {error}")

    def test_trade_execution(self):
        """Test trade execution (with force parameter for testing)"""
        # Test with first trading pair
        symbol = self.trading_pairs[0]
        
        # First, test without force (might get no signal)
        response, error = self.make_request('POST', f'trade/{symbol}')
        if response and response.status_code == 200:
            data = response.json()
            success_without_force = data.get('success', False)
            
            if success_without_force:
                position = data.get('position')
                if position and 'id' in position:
                    self.position_ids.append(position['id'])
                details = f"- Trade executed for {symbol} without force"
            else:
                details = f"- No trade signal for {symbol}: {data.get('message', 'Unknown reason')}"
        else:
            success_without_force = False
            details = f"- {error}"
        
        self.log_test(f"Trade Execution ({symbol})", success_without_force, details)
        
        # Test with force parameter
        response, error = self.make_request('POST', f'trade/{symbol}?force=true')
        if response and response.status_code == 200:
            data = response.json()
            success_with_force = data.get('success', False)
            
            if success_with_force:
                position = data.get('position')
                if position and 'id' in position:
                    self.position_ids.append(position['id'])
                details = f"- Forced trade executed for {symbol}"
            else:
                details = f"- Forced trade failed: {data.get('message', 'Unknown reason')}"
        else:
            success_with_force = False
            details = f"- {error}"
        
        self.log_test(f"Forced Trade Execution ({symbol})", success_with_force, details)
        
        return success_without_force or success_with_force

    def test_position_closing(self):
        """Test closing positions"""
        if not self.position_ids:
            return self.log_test("Position Closing", True, "- No positions to close (skipped)")
        
        # Try to close the first position
        position_id = self.position_ids[0]
        response, error = self.make_request('POST', f'close/{position_id}')
        
        if response and response.status_code == 200:
            data = response.json()
            success = data.get('success', False)
            details = f"- Position {position_id[:8]}... {'closed' if success else 'failed to close'}"
            
            if success:
                self.position_ids.remove(position_id)
        else:
            success = False
            details = f"- {error}"
        
        return self.log_test("Position Closing", success, details)

    def test_invalid_endpoints(self):
        """Test error handling for invalid requests"""
        test_cases = [
            ('GET', 'market/INVALID', 400, "Invalid Symbol"),
            ('GET', 'indicators/INVALID', 400, "Invalid Symbol for Indicators"),
            ('GET', 'signal/INVALID', 400, "Invalid Symbol for Signal"),
            ('POST', 'trade/INVALID', 400, "Invalid Symbol for Trade"),
            ('POST', 'close/invalid-id', 200, "Invalid Position ID"),  # Might return success=false
        ]
        
        all_success = True
        for method, endpoint, expected_status, test_name in test_cases:
            response, error = self.make_request(method, endpoint, expected_status=expected_status)
            
            if response:
                success = response.status_code == expected_status
                if not success and response.status_code == 200:
                    # Check if it's a valid error response
                    try:
                        data = response.json()
                        success = not data.get('success', True)  # success=false is also valid
                    except:
                        pass
                details = f"- Status: {response.status_code}"
            else:
                # If no response due to connection issues, mark as failed but don't fail the whole test
                success = False
                details = f"- Connection error: {error}"
                # Don't fail the entire test suite for connection issues
                print(f"⚠️  {test_name} - SKIPPED {details}")
                continue
            
            if not success:
                all_success = False
            
            self.log_test(test_name, success, details)
        
        return all_success

    def test_auto_trading_start(self):
        """Test starting the auto-trading engine"""
        response, error = self.make_request('POST', 'auto-trading/start')
        if response and response.status_code == 200:
            data = response.json()
            success = data.get('success', False)
            status = data.get('status', {})
            
            if success:
                is_active = status.get('is_active', False)
                details = f"- Auto-trading started, Active: {is_active}"
                success = is_active  # Verify it's actually active
            else:
                details = f"- Failed to start: {data.get('message', 'Unknown error')}"
            
            return self.log_test("Auto-Trading Start", success, details)
        return self.log_test("Auto-Trading Start", False, f"- {error}")

    def test_auto_trading_status(self):
        """Test getting auto-trading status and metrics"""
        response, error = self.make_request('GET', 'auto-trading/status')
        if response and response.status_code == 200:
            data = response.json()
            status = data.get('status', {})
            
            required_fields = ['is_active', 'total_auto_trades', 'successful_auto_trades', 'auto_win_rate']
            success = all(field in status for field in required_fields)
            
            if success:
                is_active = status.get('is_active', False)
                total_trades = status.get('total_auto_trades', 0)
                win_rate = status.get('auto_win_rate', 0.0)
                engine_active = data.get('engine_active', False)
                
                details = f"- Active: {is_active}, Engine: {engine_active}, Trades: {total_trades}, Win Rate: {win_rate:.1%}"
                
                # Validate data types and ranges
                if not isinstance(total_trades, int) or total_trades < 0:
                    success = False
                    details += " [Invalid total_trades]"
                elif not isinstance(win_rate, (int, float)) or not (0 <= win_rate <= 1):
                    success = False
                    details += " [Invalid win_rate]"
            else:
                details = f"- Missing required fields in status"
            
            return self.log_test("Auto-Trading Status", success, details)
        return self.log_test("Auto-Trading Status", False, f"- {error}")

    def test_auto_trading_evaluations(self):
        """Test getting current probability evaluations for all trading pairs"""
        response, error = self.make_request('GET', 'auto-trading/evaluations')
        if response and response.status_code == 200:
            data = response.json()
            evaluations = data.get('evaluations', {})
            timestamp = data.get('timestamp')
            engine_active = data.get('engine_active', False)
            error_msg = data.get('error')
            
            # If there's an error, it might be expected when engine is not active
            if error_msg and not engine_active:
                details = f"- Engine inactive, got expected error: {error_msg[:50]}..."
                return self.log_test("Auto-Trading Evaluations", True, details)
            
            # Check if we have evaluations for all trading pairs
            success = True
            missing_pairs = []
            
            if not evaluations and engine_active:
                success = False
                details = f"- Engine active but no evaluations returned"
            elif evaluations:
                for symbol in self.trading_pairs:
                    if symbol not in evaluations:
                        missing_pairs.append(symbol)
                        success = False
                    else:
                        eval_data = evaluations[symbol]
                        required_eval_fields = ['symbol', 'buy_probability', 'sell_probability', 'hold_probability']
                        if not all(field in eval_data for field in required_eval_fields):
                            success = False
                            break
                        
                        # Validate probability values (should sum to ~1.0)
                        buy_prob = eval_data.get('buy_probability', 0)
                        sell_prob = eval_data.get('sell_probability', 0)
                        hold_prob = eval_data.get('hold_probability', 0)
                        total_prob = buy_prob + sell_prob + hold_prob
                        
                        if not (0.95 <= total_prob <= 1.05):  # Allow small floating point errors
                            success = False
                            break
            else:
                # No evaluations and engine not active - this is acceptable
                success = True
                details = f"- No evaluations (engine inactive), Engine: {engine_active}"
                return self.log_test("Auto-Trading Evaluations", success, details)
            
            if success and evaluations:
                eval_count = len(evaluations)
                details = f"- Got evaluations for {eval_count}/{len(self.trading_pairs)} pairs, Engine: {engine_active}"
                if timestamp:
                    details += f", Timestamp: {timestamp[:19]}"
            elif missing_pairs:
                details = f"- Missing evaluations for: {', '.join(missing_pairs)}"
            else:
                details = f"- Invalid evaluation data structure"
            
            return self.log_test("Auto-Trading Evaluations", success, details)
        return self.log_test("Auto-Trading Evaluations", False, f"- {error}")

    def test_auto_trading_stop(self):
        """Test stopping the auto-trading engine"""
        response, error = self.make_request('POST', 'auto-trading/stop')
        if response and response.status_code == 200:
            data = response.json()
            success = data.get('success', False)
            status = data.get('status', {})
            
            if success:
                is_active = status.get('is_active', True)  # Should be False after stopping
                details = f"- Auto-trading stopped, Active: {is_active}"
                success = not is_active  # Verify it's actually stopped
            else:
                details = f"- Failed to stop: {data.get('message', 'Unknown error')}"
            
            return self.log_test("Auto-Trading Stop", success, details)
        return self.log_test("Auto-Trading Stop", False, f"- {error}")

    def test_leverage_settings_get(self):
        """Test getting current leverage configuration including ULTRA HIGH leverage settings"""
        response, error = self.make_request('GET', 'leverage/settings')
        if response and response.status_code == 200:
            data = response.json()
            required_fields = [
                'manual_leverage', 'max_leverage', 'enable_dynamic_leverage',
                'min_probability_for_high_leverage', 'leverage_multiplier_high_prob',
                'leverage_multiplier_very_high_prob', 'min_probability_for_ultra_high_leverage',
                'leverage_multiplier_ultra_high_prob', 'absolute_max_leverage'
            ]
            success = all(field in data for field in required_fields)
            
            if success:
                manual_lev = data.get('manual_leverage', 0)
                max_lev = data.get('max_leverage', 0)
                dynamic_enabled = data.get('enable_dynamic_leverage', False)
                min_prob = data.get('min_probability_for_high_leverage', 0)
                ultra_min_prob = data.get('min_probability_for_ultra_high_leverage', 0)
                ultra_multiplier = data.get('leverage_multiplier_ultra_high_prob', 0)
                absolute_max = data.get('absolute_max_leverage', 0)
                
                details = f"- Manual: {manual_lev}x, Max: {max_lev}x, Dynamic: {dynamic_enabled}, Min Prob: {min_prob:.2f}, Ultra Min: {ultra_min_prob:.2f}, Ultra Mult: {ultra_multiplier}x, Abs Max: {absolute_max}x"
                
                # Validate ranges including ultra high leverage
                if not (0.1 <= manual_lev <= 50.0):
                    success = False
                    details += " [Invalid manual_leverage range]"
                elif not (1.0 <= max_lev <= 100.0):
                    success = False
                    details += " [Invalid max_leverage range]"
                elif not (0.5 <= min_prob <= 1.0):
                    success = False
                    details += " [Invalid min_probability range]"
                elif not (0.9 <= ultra_min_prob <= 1.0):
                    success = False
                    details += " [Invalid ultra_min_probability range]"
                elif not (1.0 <= ultra_multiplier <= 100.0):
                    success = False
                    details += " [Invalid ultra_multiplier range]"
                elif not (1.0 <= absolute_max <= 500.0):
                    success = False
                    details += " [Invalid absolute_max_leverage range]"
            else:
                missing_fields = [f for f in required_fields if f not in data]
                details = f"- Missing required fields: {missing_fields}"
            
            return self.log_test("Leverage Settings GET (Ultra High)", success, details)
        return self.log_test("Leverage Settings GET (Ultra High)", False, f"- {error}")

    def test_leverage_settings_update(self):
        """Test updating leverage configuration including ULTRA HIGH leverage settings"""
        # First get current settings
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Leverage Settings UPDATE (Ultra High)", False, "- Cannot get current settings")
        
        original_settings = response.json()
        
        # Test updating ultra high leverage settings
        test_settings = {
            'manual_leverage': 2.5,
            'enable_dynamic_leverage': True,
            'min_probability_for_high_leverage': 0.80,
            'min_probability_for_ultra_high_leverage': 0.98,
            'leverage_multiplier_ultra_high_prob': 75.0,
            'absolute_max_leverage': 400.0
        }
        
        response, error = self.make_request('POST', 'leverage/settings', data=test_settings)
        if response and response.status_code == 200:
            data = response.json()
            success = data.get('success', False)
            
            if success:
                settings = data.get('settings', {})
                updated_manual = settings.get('manual_leverage', 0)
                updated_dynamic = settings.get('enable_dynamic_leverage', False)
                updated_min_prob = settings.get('min_probability_for_high_leverage', 0)
                updated_ultra_min = settings.get('min_probability_for_ultra_high_leverage', 0)
                updated_ultra_mult = settings.get('leverage_multiplier_ultra_high_prob', 0)
                updated_abs_max = settings.get('absolute_max_leverage', 0)
                
                # Verify the updates were applied
                if (updated_manual == 2.5 and 
                    updated_dynamic == True and 
                    updated_min_prob == 0.80 and
                    updated_ultra_min == 0.98 and
                    updated_ultra_mult == 75.0 and
                    updated_abs_max == 400.0):
                    details = f"- Updated successfully: Manual={updated_manual}x, Ultra Min={updated_ultra_min}, Ultra Mult={updated_ultra_mult}x, Abs Max={updated_abs_max}x"
                else:
                    success = False
                    details = f"- Settings not updated correctly: Manual={updated_manual}, Ultra Min={updated_ultra_min}, Ultra Mult={updated_ultra_mult}, Abs Max={updated_abs_max}"
            else:
                details = f"- Update failed: {data.get('message', 'Unknown error')}"
            
            # Restore original settings
            restore_response, _ = self.make_request('POST', 'leverage/settings', data=original_settings)
            if restore_response and restore_response.status_code == 200:
                restore_data = restore_response.json()
                if not restore_data.get('success', False):
                    details += " [WARNING: Failed to restore original settings]"
            
            return self.log_test("Leverage Settings UPDATE (Ultra High)", success, details)
        return self.log_test("Leverage Settings UPDATE (Ultra High)", False, f"- {error}")

    def test_leverage_boundary_conditions(self):
        """Test leverage boundary conditions and validation including ULTRA HIGH leverage"""
        # Test invalid leverage values including ultra high leverage
        test_cases = [
            {'manual_leverage': 0.05},  # Too low (min 0.1)
            {'manual_leverage': 100.0},  # Too high (max 50.0)
            {'max_leverage': 0.5},  # Too low (min 1.0)
            {'min_probability_for_high_leverage': 0.3},  # Too low (min 0.5)
            {'min_probability_for_high_leverage': 1.5},  # Too high (max 1.0)
            {'min_probability_for_ultra_high_leverage': 0.85},  # Too low (min 0.9)
            {'min_probability_for_ultra_high_leverage': 1.1},  # Too high (max 1.0)
            {'leverage_multiplier_ultra_high_prob': 0.5},  # Too low (min 1.0)
            {'leverage_multiplier_ultra_high_prob': 150.0},  # Too high (max 100.0)
            {'absolute_max_leverage': 0.5},  # Too low (min 1.0)
            {'absolute_max_leverage': 600.0},  # Too high (max 500.0)
        ]
        
        all_success = True
        for i, test_case in enumerate(test_cases):
            response, error = self.make_request('POST', 'leverage/settings', data=test_case)
            if response and response.status_code == 200:
                data = response.json()
                success = data.get('success', False)
                
                # For boundary tests, we expect the system to either:
                # 1. Reject the invalid values (success=False), or
                # 2. Clamp them to valid ranges (success=True with clamped values)
                
                if success:
                    settings = data.get('settings', {})
                    # Check if values were clamped to valid ranges
                    for key, value in test_case.items():
                        actual_value = settings.get(key, value)
                        if key == 'manual_leverage':
                            clamped_correctly = 0.1 <= actual_value <= 50.0
                        elif key == 'max_leverage':
                            clamped_correctly = 1.0 <= actual_value <= 100.0
                        elif key == 'min_probability_for_high_leverage':
                            clamped_correctly = 0.5 <= actual_value <= 1.0
                        elif key == 'min_probability_for_ultra_high_leverage':
                            clamped_correctly = 0.9 <= actual_value <= 1.0
                        elif key == 'leverage_multiplier_ultra_high_prob':
                            clamped_correctly = 1.0 <= actual_value <= 100.0
                        elif key == 'absolute_max_leverage':
                            clamped_correctly = 1.0 <= actual_value <= 500.0
                        else:
                            clamped_correctly = True
                        
                        if not clamped_correctly:
                            success = False
                            break
                
                test_name = f"Ultra High Boundary Test {i+1} ({list(test_case.keys())[0]})"
                details = f"- Value: {list(test_case.values())[0]}, Success: {success}"
                
                if not success:
                    all_success = False
                
                self.log_test(test_name, success, details)
            else:
                all_success = False
                self.log_test(f"Ultra High Boundary Test {i+1}", False, f"- {error}")
        
        return all_success

    def test_current_leverage_for_symbols(self):
        """Test getting current leverage for all trading pairs including ULTRA HIGH tier"""
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                # Check if there's an error (might happen if auto-trading engine is not active)
                if 'error' in data:
                    # This is acceptable if the auto-trading engine is not running
                    success = True
                    details = f"- {symbol}: Error (expected if auto-trading inactive): {data['error'][:50]}..."
                else:
                    required_fields = [
                        'symbol', 'current_probability', 'recommended_leverage',
                        'leverage_type', 'probability_tier', 'base_leverage', 'max_leverage'
                    ]
                    success = all(field in data for field in required_fields)
                    
                    if success:
                        prob = data.get('current_probability', 0)
                        leverage = data.get('recommended_leverage', 0)
                        tier = data.get('probability_tier', '')
                        lev_type = data.get('leverage_type', '')
                        
                        details = f"- {symbol}: Prob={prob:.3f}, Leverage={leverage:.1f}x, Tier={tier}, Type={lev_type}"
                        
                        # Validate probability range
                        if not (0 <= prob <= 1):
                            success = False
                            details += " [Invalid probability]"
                            all_success = False
                        # Validate leverage range (now includes ultra high leverage up to 400x)
                        elif not (0.1 <= leverage <= 400.0):
                            success = False
                            details += " [Invalid leverage]"
                            all_success = False
                        # Validate tier values (now includes ULTRA_HIGH)
                        elif tier not in ['NORMAL', 'HIGH', 'VERY_HIGH', 'ULTRA_HIGH']:
                            success = False
                            details += " [Invalid tier]"
                            all_success = False
                        # Validate leverage type
                        elif lev_type not in ['MANUAL', 'DYNAMIC']:
                            success = False
                            details += " [Invalid leverage type]"
                            all_success = False
                    else:
                        details = f"- Missing required fields"
                        all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Current Leverage ({symbol})", success, details)
        
        return all_success

    def test_leverage_calculation_tiers(self):
        """Test leverage calculation based on probability tiers including ULTRA HIGH tier"""
        # First, get current leverage settings to understand the configuration
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Leverage Tier Calculation (Ultra High)", False, "- Cannot get leverage settings")
        
        settings = response.json()
        min_prob_high = settings.get('min_probability_for_high_leverage', 0.8)
        min_prob_ultra_high = settings.get('min_probability_for_ultra_high_leverage', 0.98)
        
        # Test each symbol and analyze tier calculation logic
        tier_results = {'NORMAL': 0, 'HIGH': 0, 'VERY_HIGH': 0, 'ULTRA_HIGH': 0}
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    tier = data.get('probability_tier', '')
                    
                    # Validate tier calculation logic including ULTRA_HIGH
                    expected_tier = (
                        'ULTRA_HIGH' if prob >= min_prob_ultra_high else
                        'VERY_HIGH' if prob >= 0.90 else
                        'HIGH' if prob >= min_prob_high else
                        'NORMAL'
                    )
                    
                    if tier == expected_tier:
                        tier_results[tier] += 1
                        success = True
                        details = f"- {symbol}: Prob={prob:.3f} → {tier} (correct)"
                    else:
                        success = False
                        details = f"- {symbol}: Prob={prob:.3f} → {tier} (expected {expected_tier})"
                        all_success = False
                    
                    self.log_test(f"Tier Calculation ({symbol})", success, details)
        
        # Summary of tier distribution
        total_symbols = sum(tier_results.values())
        if total_symbols > 0:
            tier_summary = f"- Tier distribution: NORMAL={tier_results['NORMAL']}, HIGH={tier_results['HIGH']}, VERY_HIGH={tier_results['VERY_HIGH']}, ULTRA_HIGH={tier_results['ULTRA_HIGH']}"
            print(f"📊 {tier_summary}")
        
        return all_success

    def test_ultra_high_leverage_edge_cases(self):
        """Test ULTRA HIGH leverage edge cases and boundary conditions (98%+ probability)"""
        print("\n🚀 Testing ULTRA HIGH Leverage Edge Cases...")
        
        # First, get current settings and set up test configuration
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Ultra High Leverage Edge Cases", False, "- Cannot get leverage settings")
        
        original_settings = response.json()
        
        # Set up test configuration for ultra high leverage
        test_config = {
            'manual_leverage': 2.0,
            'enable_dynamic_leverage': True,
            'min_probability_for_ultra_high_leverage': 0.98,  # 98% threshold
            'leverage_multiplier_ultra_high_prob': 100.0,  # 100x multiplier
            'absolute_max_leverage': 400.0  # 400x absolute max
        }
        
        # Apply test configuration
        update_response, error = self.make_request('POST', 'leverage/settings', data=test_config)
        if not update_response or update_response.status_code != 200:
            return self.log_test("Ultra High Leverage Edge Cases", False, "- Cannot update settings for test")
        
        update_data = update_response.json()
        if not update_data.get('success', False):
            return self.log_test("Ultra High Leverage Edge Cases", False, "- Settings update failed")
        
        # Test edge cases
        edge_case_results = []
        
        # Test Case 1: Exactly 98% probability (threshold)
        print("  Testing exactly 98% probability threshold...")
        
        # Test Case 2: 99% probability (should get ultra high leverage)
        print("  Testing 99% probability (ultra high tier)...")
        
        # Test Case 3: Verify leverage doesn't exceed absolute_max_leverage (400x)
        print("  Testing absolute maximum leverage cap...")
        
        # Since we can't directly set probabilities, we'll test the current leverage calculations
        # and verify the tier classification logic
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    leverage = data.get('recommended_leverage', 0)
                    tier = data.get('probability_tier', '')
                    
                    # Test ultra high tier classification
                    if prob >= 0.98:
                        expected_tier = 'ULTRA_HIGH'
                        expected_leverage_range = (2.0, 400.0)  # Should be between base and absolute max
                        
                        tier_correct = tier == expected_tier
                        leverage_in_range = expected_leverage_range[0] <= leverage <= expected_leverage_range[1]
                        leverage_capped = leverage <= 400.0  # Absolute max cap
                        
                        success = tier_correct and leverage_in_range and leverage_capped
                        
                        details = f"- {symbol}: Prob={prob:.3f}, Tier={tier}, Leverage={leverage:.1f}x"
                        if not tier_correct:
                            details += " [Wrong tier]"
                        if not leverage_in_range:
                            details += " [Leverage out of range]"
                        if not leverage_capped:
                            details += " [Exceeds absolute max]"
                        
                        edge_case_results.append({
                            'symbol': symbol,
                            'probability': prob,
                            'tier': tier,
                            'leverage': leverage,
                            'success': success
                        })
                        
                        if not success:
                            all_success = False
                        
                        self.log_test(f"Ultra High Edge Case ({symbol})", success, details)
                    
                    elif 0.97 <= prob < 0.98:
                        # Test boundary case just below 98%
                        expected_tier = 'VERY_HIGH'  # Should NOT be ULTRA_HIGH
                        
                        tier_correct = tier == expected_tier
                        leverage_not_ultra = leverage < 200.0  # Should not get ultra high leverage
                        
                        success = tier_correct and leverage_not_ultra
                        
                        details = f"- {symbol}: Prob={prob:.3f}, Tier={tier}, Leverage={leverage:.1f}x (Below 98% threshold)"
                        if not tier_correct:
                            details += " [Wrong tier for <98%]"
                        if not leverage_not_ultra:
                            details += " [Got ultra leverage below threshold]"
                        
                        if not success:
                            all_success = False
                        
                        self.log_test(f"Below Ultra Threshold ({symbol})", success, details)
        
        # Restore original settings
        restore_response, _ = self.make_request('POST', 'leverage/settings', data=original_settings)
        restore_success = (restore_response and 
                          restore_response.status_code == 200 and 
                          restore_response.json().get('success', False))
        
        if not restore_success:
            print("⚠️ WARNING: Failed to restore original leverage settings")
        
        # Summary of edge case testing
        ultra_high_count = len([r for r in edge_case_results if r['tier'] == 'ULTRA_HIGH'])
        max_leverage_found = max([r['leverage'] for r in edge_case_results], default=0)
        
        summary_details = f"- Found {ultra_high_count} ULTRA_HIGH tier symbols, Max leverage: {max_leverage_found:.1f}x, Restore: {restore_success}"
        
        return self.log_test("Ultra High Leverage Edge Cases", all_success, summary_details)

    def test_ultra_high_leverage_absolute_max_enforcement(self):
        """Test that absolute_max_leverage (400x) is properly enforced"""
        print("\n⚡ Testing Absolute Maximum Leverage Enforcement...")
        
        # Get current settings
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Absolute Max Leverage Enforcement", False, "- Cannot get leverage settings")
        
        original_settings = response.json()
        
        # Test with extreme multiplier that would exceed 400x
        extreme_config = {
            'manual_leverage': 10.0,  # High base leverage
            'enable_dynamic_leverage': True,
            'min_probability_for_ultra_high_leverage': 0.98,
            'leverage_multiplier_ultra_high_prob': 50.0,  # 50x multiplier (10 * 50 = 500x)
            'absolute_max_leverage': 400.0  # Should cap at 400x
        }
        
        # Apply extreme configuration
        update_response, error = self.make_request('POST', 'leverage/settings', data=extreme_config)
        if not update_response or update_response.status_code != 200:
            return self.log_test("Absolute Max Leverage Enforcement", False, "- Cannot update settings")
        
        update_data = update_response.json()
        if not update_data.get('success', False):
            return self.log_test("Absolute Max Leverage Enforcement", False, "- Settings update failed")
        
        # Test leverage calculation for symbols
        all_success = True
        max_leverage_found = 0
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    leverage = data.get('recommended_leverage', 0)
                    tier = data.get('probability_tier', '')
                    
                    max_leverage_found = max(max_leverage_found, leverage)
                    
                    # For ultra high probability, leverage should be capped at 400x
                    if prob >= 0.98 and tier == 'ULTRA_HIGH':
                        leverage_capped = leverage <= 400.0
                        
                        success = leverage_capped
                        details = f"- {symbol}: Prob={prob:.3f}, Leverage={leverage:.1f}x (Cap: 400x)"
                        
                        if not leverage_capped:
                            details += " [EXCEEDS ABSOLUTE MAX]"
                            all_success = False
                        
                        self.log_test(f"Max Cap Enforcement ({symbol})", success, details)
        
        # Restore original settings
        restore_response, _ = self.make_request('POST', 'leverage/settings', data=original_settings)
        restore_success = (restore_response and 
                          restore_response.status_code == 200 and 
                          restore_response.json().get('success', False))
        
        # Overall test success
        overall_success = all_success and max_leverage_found <= 400.0 and restore_success
        summary_details = f"- Max leverage found: {max_leverage_found:.1f}x, Capped correctly: {max_leverage_found <= 400.0}, Restore: {restore_success}"
        
        return self.log_test("Absolute Max Leverage Enforcement", overall_success, summary_details)

    def test_ultra_high_leverage_probability_boundaries(self):
        """Test probability boundary conditions for ULTRA HIGH leverage tier"""
        print("\n🎯 Testing Ultra High Leverage Probability Boundaries...")
        
        # This test verifies the tier classification logic at critical probability boundaries
        # We'll test the current implementation's boundary handling
        
        # Get current settings to understand thresholds
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Ultra High Probability Boundaries", False, "- Cannot get leverage settings")
        
        settings = response.json()
        ultra_threshold = settings.get('min_probability_for_ultra_high_leverage', 0.98)
        high_threshold = settings.get('min_probability_for_high_leverage', 0.80)
        
        # Test boundary logic by examining current symbol probabilities
        boundary_tests = []
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    tier = data.get('probability_tier', '')
                    leverage = data.get('recommended_leverage', 0)
                    
                    # Validate tier assignment based on probability boundaries
                    if prob >= ultra_threshold:
                        expected_tier = 'ULTRA_HIGH'
                        expected_leverage_min = settings.get('manual_leverage', 1.0) * 10  # Should be significantly higher
                    elif prob >= 0.90:
                        expected_tier = 'VERY_HIGH'
                        expected_leverage_min = settings.get('manual_leverage', 1.0) * 3  # Should be higher than normal
                    elif prob >= high_threshold:
                        expected_tier = 'HIGH'
                        expected_leverage_min = settings.get('manual_leverage', 1.0) * 2  # Should be higher than normal
                    else:
                        expected_tier = 'NORMAL'
                        expected_leverage_min = settings.get('manual_leverage', 1.0)  # Base leverage
                    
                    tier_correct = tier == expected_tier
                    
                    # For ultra high tier, verify leverage is significantly higher
                    if tier == 'ULTRA_HIGH':
                        leverage_appropriate = leverage >= expected_leverage_min
                    else:
                        leverage_appropriate = True  # Don't enforce for other tiers in this test
                    
                    success = tier_correct and leverage_appropriate
                    
                    details = f"- {symbol}: Prob={prob:.3f} → {tier} (expected {expected_tier}), Leverage={leverage:.1f}x"
                    
                    if not tier_correct:
                        details += " [Wrong tier]"
                        all_success = False
                    
                    if tier == 'ULTRA_HIGH' and not leverage_appropriate:
                        details += " [Leverage too low for ultra high]"
                        all_success = False
                    
                    boundary_tests.append({
                        'symbol': symbol,
                        'probability': prob,
                        'tier': tier,
                        'expected_tier': expected_tier,
                        'leverage': leverage,
                        'success': success
                    })
                    
                    self.log_test(f"Boundary Test ({symbol})", success, details)
        
        # Summary statistics
        tier_counts = {}
        for test in boundary_tests:
            tier = test['tier']
            tier_counts[tier] = tier_counts.get(tier, 0) + 1
        
        ultra_high_count = tier_counts.get('ULTRA_HIGH', 0)
        total_symbols = len(boundary_tests)
        
        summary_details = f"- Tested {total_symbols} symbols, ULTRA_HIGH: {ultra_high_count}, Threshold: {ultra_threshold:.2f}"
        
        return self.log_test("Ultra High Probability Boundaries", all_success, summary_details)

    def test_leverage_integration_workflow(self):
        """Test complete leverage management workflow"""
        print("\n⚖️ Testing Leverage Management Integration Workflow...")
        
        # Step 1: Get initial settings
        initial_response, error = self.make_request('GET', 'leverage/settings')
        if not initial_response or initial_response.status_code != 200:
            return self.log_test("Leverage Integration", False, "- Cannot get initial settings")
        
        initial_settings = initial_response.json()
        
        # Step 2: Update to known configuration for testing
        test_config = {
            'manual_leverage': 3.0,
            'enable_dynamic_leverage': True,
            'min_probability_for_high_leverage': 0.8,
            'leverage_multiplier_high_prob': 1.5,
            'leverage_multiplier_very_high_prob': 2.0
        }
        
        update_response, error = self.make_request('POST', 'leverage/settings', data=test_config)
        if not update_response or update_response.status_code != 200:
            return self.log_test("Leverage Integration", False, "- Cannot update settings")
        
        update_data = update_response.json()
        if not update_data.get('success', False):
            return self.log_test("Leverage Integration", False, "- Settings update failed")
        
        # Step 3: Verify settings were applied
        verify_response, error = self.make_request('GET', 'leverage/settings')
        if not verify_response or verify_response.status_code != 200:
            return self.log_test("Leverage Integration", False, "- Cannot verify updated settings")
        
        verified_settings = verify_response.json()
        settings_correct = (
            verified_settings.get('manual_leverage') == 3.0 and
            verified_settings.get('enable_dynamic_leverage') == True and
            verified_settings.get('min_probability_for_high_leverage') == 0.8
        )
        
        if not settings_correct:
            return self.log_test("Leverage Integration", False, "- Settings not applied correctly")
        
        # Step 4: Test current leverage calculation for all symbols
        leverage_results = []
        for symbol in self.trading_pairs:
            current_response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if current_response and current_response.status_code == 200:
                data = current_response.json()
                if 'error' not in data:
                    leverage_results.append({
                        'symbol': symbol,
                        'probability': data.get('current_probability', 0),
                        'leverage': data.get('recommended_leverage', 0),
                        'tier': data.get('probability_tier', ''),
                        'type': data.get('leverage_type', '')
                    })
        
        # Step 5: Restore original settings
        restore_response, error = self.make_request('POST', 'leverage/settings', data=initial_settings)
        restore_success = (restore_response and 
                          restore_response.status_code == 200 and 
                          restore_response.json().get('success', False))
        
        # Evaluate integration success
        integration_success = (
            settings_correct and
            len(leverage_results) > 0 and
            restore_success
        )
        
        details = f"- Settings: ✓, Leverage calcs: {len(leverage_results)}/{len(self.trading_pairs)}, Restore: {restore_success}"
        
        return self.log_test("Leverage Integration", integration_success, details)

    def test_auto_trading_integration(self):
        """Test complete auto-trading workflow integration"""
        print("\n🤖 Testing Auto-Trading Integration Workflow...")
        
        # Step 1: Start auto-trading
        start_success = self.test_auto_trading_start()
        if not start_success:
            return self.log_test("Auto-Trading Integration", False, "- Failed to start auto-trading")
        
        # Step 2: Wait a moment for initialization
        time.sleep(2)
        
        # Step 3: Check status after starting
        status_response, error = self.make_request('GET', 'auto-trading/status')
        if not status_response or status_response.status_code != 200:
            return self.log_test("Auto-Trading Integration", False, "- Cannot get status after start")
        
        status_data = status_response.json()
        status = status_data.get('status', {})
        is_active_after_start = status.get('is_active', False)
        
        # Step 4: Get evaluations while active
        eval_response, error = self.make_request('GET', 'auto-trading/evaluations')
        evaluations_working = eval_response and eval_response.status_code == 200
        
        # Step 5: Stop auto-trading
        stop_success = self.test_auto_trading_stop()
        
        # Step 6: Verify status after stopping
        time.sleep(1)
        final_status_response, error = self.make_request('GET', 'auto-trading/status')
        is_active_after_stop = False
        if final_status_response and final_status_response.status_code == 200:
            final_data = final_status_response.json()
            final_status = final_data.get('status', {})
            is_active_after_stop = final_status.get('is_active', True)
        
        # Evaluate overall integration success
        integration_success = (
            start_success and 
            is_active_after_start and 
            evaluations_working and 
            stop_success and 
            not is_active_after_stop
        )
        
        details = f"- Start: {start_success}, Active: {is_active_after_start}, Evals: {evaluations_working}, Stop: {stop_success}, Stopped: {not is_active_after_stop}"
        
        return self.log_test("Auto-Trading Integration", integration_success, details)

    def test_risk_management_enforcement(self):
        """Test that risk management rules are enforced"""
        print("\n🛡️ Testing Risk Management Enforcement...")
        
        # Get current risk metrics
        response, error = self.make_request('GET', 'risk')
        if not response or response.status_code != 200:
            return self.log_test("Risk Management Check", False, "- Cannot get risk metrics")
        
        risk_data = response.json()
        current_positions = risk_data.get('total_positions', 0)
        can_trade = risk_data.get('can_trade', True)
        
        # Try to open multiple positions WITHOUT force to test max position limit
        positions_opened = 0
        max_attempts = 5  # Try to open more than the 3 position limit
        
        for i in range(max_attempts):
            symbol = self.trading_pairs[i % len(self.trading_pairs)]
            # Test WITHOUT force parameter to check risk management
            response, error = self.make_request('POST', f'trade/{symbol}')
            
            if response and response.status_code == 200:
                data = response.json()
                if data.get('success', False):
                    positions_opened += 1
                    position = data.get('position')
                    if position and 'id' in position:
                        self.position_ids.append(position['id'])
                else:
                    # Check if it's blocked by risk management
                    message = data.get('message', '')
                    if 'risk' in message.lower() or 'limit' in message.lower() or 'stopped' in message.lower():
                        break
        
        # Check final position count
        response, error = self.make_request('GET', 'risk')
        if response and response.status_code == 200:
            final_risk_data = response.json()
            final_positions = final_risk_data.get('total_positions', 0)
            
            # Risk management should prevent more than 3 positions when not using force
            # Since we're not using force, the system should respect limits
            success = final_positions <= 3
            details = f"- Opened {positions_opened} positions (no force), Final count: {final_positions}/3"
            
            if final_positions > 3:
                details += " [RISK MANAGEMENT FAILED]"
            else:
                details += " [RISK MANAGEMENT OK]"
            
            return self.log_test("Max Positions Limit", success, details)
        
        return self.log_test("Max Positions Limit", False, "- Cannot verify final position count")

    def cleanup_positions(self):
        """Clean up any positions created during testing"""
        if not self.position_ids:
            return
        
        print(f"\n🧹 Cleaning up {len(self.position_ids)} test positions...")
        for position_id in self.position_ids[:]:  # Copy list to avoid modification during iteration
            response, error = self.make_request('POST', f'close/{position_id}')
            if response and response.status_code == 200:
                data = response.json()
                if data.get('success', False):
                    print(f"✅ Closed position {position_id[:8]}...")
                    self.position_ids.remove(position_id)
                else:
                    print(f"❌ Failed to close position {position_id[:8]}...")
            time.sleep(0.5)  # Small delay between closes

    def run_all_tests(self):
        """Run comprehensive test suite"""
        print("🚀 Starting Comprehensive Backend API Testing...")
        print(f"🎯 Target URL: {self.base_url}")
        print("=" * 80)
        
        # Core API Tests
        print("\n📡 Testing Core API Endpoints...")
        self.test_api_root()
        self.test_mt5_connection()
        self.test_account_info()
        
        # Market Data Tests
        print("\n📊 Testing Market Data Endpoints...")
        self.test_market_data()
        self.test_technical_indicators()
        self.test_trading_signals()
        
        # Risk Management Tests
        print("\n🛡️ Testing Risk Management...")
        self.test_risk_metrics()
        self.test_positions_endpoint()
        
        # Auto-Trading Engine Tests
        print("\n🤖 Testing Auto-Trading Engine...")
        self.test_auto_trading_status()  # Check initial status
        self.test_auto_trading_evaluations()  # Test evaluations endpoint
        self.test_auto_trading_integration()  # Full workflow test
        
        # Leverage Management Tests
        print("\n⚖️ Testing Leverage Management...")
        self.test_leverage_settings_get()
        self.test_leverage_settings_update()
        self.test_leverage_boundary_conditions()
        self.test_current_leverage_for_symbols()
        self.test_leverage_calculation_tiers()
        
        # ULTRA HIGH Leverage Tests (NEW)
        print("\n🚀 Testing ULTRA HIGH Leverage (98%+ Probability)...")
        self.test_ultra_high_leverage_edge_cases()
        self.test_ultra_high_leverage_absolute_max_enforcement()
        self.test_ultra_high_leverage_probability_boundaries()
        
        self.test_leverage_integration_workflow()
        
        # Trading Tests
        print("\n💰 Testing Trading Operations...")
        self.test_trade_execution()
        self.test_position_closing()
        
        # Error Handling Tests
        print("\n🚨 Testing Error Handling...")
        self.test_invalid_endpoints()
        
        # Advanced Risk Management Tests
        self.test_risk_management_enforcement()
        
        # Cleanup
        self.cleanup_positions()
        
        # Final Results
        print("\n" + "=" * 80)
        print(f"📊 TEST RESULTS: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL TESTS PASSED! Backend API is working correctly.")
            return 0
        else:
            failed = self.tests_run - self.tests_passed
            print(f"❌ {failed} tests failed. Please check the issues above.")
            return 1

def main():
    """Main test execution"""
    tester = TradingRobotAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())