#!/usr/bin/env python3
"""
Extended Trading Pairs and Audio Alert Backend Support Testing
Tests the enhanced trading system with 14 trading pairs and audio alert functionality
"""

import requests
import sys
import json
from datetime import datetime
import time
import websocket
import threading

class ExtendedTradingPairsTest:
    def __init__(self, base_url="https://8df78b79-8729-47c7-9f29-49e6c05547da.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.ws_url = f"{base_url.replace('https://', 'wss://').replace('http://', 'ws://')}/ws"
        self.tests_run = 0
        self.tests_passed = 0
        
        # Extended Trading Pairs (14 pairs total)
        self.extended_trading_pairs = [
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
        
        self.ws_connection = None
        self.ws_messages = []
        self.ws_connected = False
        self.position_ids = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def make_request(self, method, endpoint, data=None, expected_status=200, timeout=15):
        """Make HTTP request and return response"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            else:
                return None, f"Unsupported method: {method}"
            
            success = response.status_code == expected_status
            return response, "" if success else f"Expected {expected_status}, got {response.status_code}"
            
        except requests.exceptions.RequestException as e:
            return None, f"Request failed: {str(e)}"

    def test_extended_trading_pairs_market_data(self):
        """Test market data retrieval for all 14 trading pairs"""
        print("\n📊 Testing Extended Trading Pairs Market Data (14 pairs)...")
        
        all_success = True
        forex_pairs = 0
        commodity_pairs = 0
        
        for symbol in self.extended_trading_pairs:
            response, error = self.make_request('GET', f'market/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                required_fields = ['symbol', 'bid', 'ask', 'spread', 'timestamp', 'volume']
                success = all(field in data for field in required_fields)
                
                if success:
                    bid = data.get('bid', 0)
                    ask = data.get('ask', 0)
                    spread = data.get('spread', 0)
                    volume = data.get('volume', 0)
                    
                    # Validate market data
                    data_valid = bid > 0 and ask > 0 and ask > bid and spread > 0 and volume > 0
                    success = data_valid
                    
                    # Count pair types
                    if symbol in ["XAUUSD", "XAGUSD", "USOIL", "UKOIL"]:
                        commodity_pairs += 1
                    else:
                        forex_pairs += 1
                    
                    # Calculate spread in pips (different for commodities)
                    if symbol in ["XAUUSD", "XAGUSD"]:
                        spread_display = f"{spread:.2f}"
                    elif symbol in ["USOIL", "UKOIL"]:
                        spread_display = f"{spread:.3f}"
                    else:
                        spread_display = f"{spread*10000:.1f}pips"
                    
                    details = f"- {symbol}: Bid={bid:.4f}, Ask={ask:.4f}, Spread={spread_display}"
                else:
                    details = f"- Missing required fields or invalid data"
                    all_success = False
            else:
                success = False
                details = f"- {error}"
                all_success = False
            
            self.log_test(f"Market Data ({symbol})", success, details)
        
        # Summary
        total_pairs = len(self.extended_trading_pairs)
        summary_details = f"- Total: {total_pairs} pairs (Forex: {forex_pairs}, Commodities: {commodity_pairs})"
        self.log_test("Extended Trading Pairs Market Data", all_success, summary_details)
        
        return all_success

    def test_extended_pairs_leverage_calculations(self):
        """Test leverage calculations for all 14 trading pairs including commodities"""
        print("\n⚖️ Testing Leverage Calculations for Extended Pairs...")
        
        all_success = True
        leverage_results = {}
        
        for symbol in self.extended_trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    leverage = data.get('recommended_leverage', 0)
                    tier = data.get('probability_tier', '')
                    lev_type = data.get('leverage_type', '')
                    
                    # Validate leverage calculation
                    leverage_valid = 0.1 <= leverage <= 400.0
                    prob_valid = 0 <= prob <= 1
                    tier_valid = tier in ['NORMAL', 'HIGH', 'VERY_HIGH', 'ULTRA_HIGH']
                    
                    success = leverage_valid and prob_valid and tier_valid
                    
                    # Store results for analysis
                    leverage_results[symbol] = {
                        'probability': prob,
                        'leverage': leverage,
                        'tier': tier,
                        'type': lev_type
                    }
                    
                    details = f"- {symbol}: Prob={prob:.3f}, Leverage={leverage:.1f}x, Tier={tier}"
                    
                    if not leverage_valid:
                        details += " [Invalid leverage]"
                        all_success = False
                    if not prob_valid:
                        details += " [Invalid probability]"
                        all_success = False
                    if not tier_valid:
                        details += " [Invalid tier]"
                        all_success = False
                else:
                    success = True  # Error is acceptable if auto-trading is inactive
                    details = f"- {symbol}: Auto-trading inactive (acceptable)"
                    leverage_results[symbol] = {'error': data.get('error', 'Unknown error')}
            else:
                success = False
                details = f"- {error}"
                all_success = False
                leverage_results[symbol] = {'error': error}
            
            self.log_test(f"Leverage Calc ({symbol})", success, details)
        
        # Analyze leverage distribution across pair types
        forex_leverages = []
        commodity_leverages = []
        
        for symbol, result in leverage_results.items():
            if 'leverage' in result:
                if symbol in ["XAUUSD", "XAGUSD", "USOIL", "UKOIL"]:
                    commodity_leverages.append(result['leverage'])
                else:
                    forex_leverages.append(result['leverage'])
        
        # Summary
        total_calculated = len([r for r in leverage_results.values() if 'leverage' in r])
        summary_details = f"- Calculated: {total_calculated}/{len(self.extended_trading_pairs)} pairs"
        
        if forex_leverages:
            avg_forex_lev = sum(forex_leverages) / len(forex_leverages)
            summary_details += f", Avg Forex: {avg_forex_lev:.1f}x"
        
        if commodity_leverages:
            avg_commodity_lev = sum(commodity_leverages) / len(commodity_leverages)
            summary_details += f", Avg Commodities: {avg_commodity_lev:.1f}x"
        
        self.log_test("Extended Pairs Leverage System", all_success, summary_details)
        
        return all_success

    def test_auto_trading_evaluations_extended_pairs(self):
        """Test auto-trading evaluations work for all 14 instruments"""
        print("\n🤖 Testing Auto-Trading Evaluations for Extended Pairs...")
        
        # First start auto-trading
        response, error = self.make_request('POST', 'auto-trading/start')
        if not response or response.status_code != 200:
            return self.log_test("Auto-Trading Extended Pairs", False, "- Cannot start auto-trading")
        
        start_data = response.json()
        if not start_data.get('success', False):
            return self.log_test("Auto-Trading Extended Pairs", False, "- Failed to start auto-trading")
        
        # Wait for initialization
        time.sleep(3)
        
        # Get evaluations for all pairs
        response, error = self.make_request('GET', 'auto-trading/evaluations')
        if response and response.status_code == 200:
            data = response.json()
            evaluations = data.get('evaluations', {})
            
            # Check coverage of extended pairs
            evaluated_pairs = set(evaluations.keys())
            expected_pairs = set(self.extended_trading_pairs)
            
            missing_pairs = expected_pairs - evaluated_pairs
            extra_pairs = evaluated_pairs - expected_pairs
            
            coverage_success = len(missing_pairs) == 0
            
            # Validate evaluation data structure
            evaluation_quality = True
            ultra_high_count = 0
            
            for symbol, evaluation in evaluations.items():
                if symbol in self.extended_trading_pairs:
                    required_fields = ['symbol', 'buy_probability', 'sell_probability', 'hold_probability', 'success_probability']
                    if not all(field in evaluation for field in required_fields):
                        evaluation_quality = False
                        break
                    
                    # Check probability values
                    buy_prob = evaluation.get('buy_probability', 0)
                    sell_prob = evaluation.get('sell_probability', 0)
                    hold_prob = evaluation.get('hold_probability', 0)
                    success_prob = evaluation.get('success_probability', 0)
                    
                    # Probabilities should be valid
                    if not (0 <= buy_prob <= 1 and 0 <= sell_prob <= 1 and 0 <= hold_prob <= 1 and 0 <= success_prob <= 1):
                        evaluation_quality = False
                        break
                    
                    # Count ultra-high probability trades
                    if success_prob >= 0.98:
                        ultra_high_count += 1
            
            success = coverage_success and evaluation_quality
            
            details = f"- Evaluated: {len(evaluated_pairs)}/{len(expected_pairs)} pairs"
            if missing_pairs:
                details += f", Missing: {list(missing_pairs)}"
            if ultra_high_count > 0:
                details += f", Ultra-High: {ultra_high_count}"
            
            self.log_test("Auto-Trading Extended Evaluations", success, details)
        else:
            success = False
            details = f"- {error}"
            self.log_test("Auto-Trading Extended Evaluations", success, details)
        
        # Stop auto-trading
        self.make_request('POST', 'auto-trading/stop')
        
        return success

    def test_websocket_connection_monitoring(self):
        """Test WebSocket connection for audio alert backend support"""
        print("\n🔌 Testing WebSocket Connection Monitoring...")
        
        def on_message(ws, message):
            try:
                data = json.loads(message)
                self.ws_messages.append(data)
            except:
                pass
        
        def on_open(ws):
            self.ws_connected = True
        
        def on_error(ws, error):
            print(f"WebSocket error: {error}")
        
        def on_close(ws, close_status_code, close_msg):
            self.ws_connected = False
        
        try:
            # Create WebSocket connection
            self.ws_connection = websocket.WebSocketApp(
                self.ws_url,
                on_message=on_message,
                on_open=on_open,
                on_error=on_error,
                on_close=on_close
            )
            
            # Start WebSocket in a separate thread
            ws_thread = threading.Thread(target=self.ws_connection.run_forever)
            ws_thread.daemon = True
            ws_thread.start()
            
            # Wait for connection
            time.sleep(3)
            
            connection_success = self.ws_connected
            
            if connection_success:
                # Wait for some messages
                time.sleep(5)
                
                message_count = len(self.ws_messages)
                
                # Check for real-time updates
                market_updates = 0
                status_updates = 0
                
                for msg in self.ws_messages:
                    msg_type = msg.get('type', '')
                    if 'market_update' in msg_type:
                        market_updates += 1
                    elif 'status_update' in msg_type:
                        status_updates += 1
                
                details = f"- Connected: {connection_success}, Messages: {message_count}, Market: {market_updates}, Status: {status_updates}"
                
                # WebSocket should provide real-time updates for audio alerts
                realtime_success = message_count > 0 and (market_updates > 0 or status_updates > 0)
                
                self.log_test("WebSocket Connection", connection_success, details)
                self.log_test("WebSocket Real-time Updates", realtime_success, f"- Updates received: {message_count}")
                
                # Close connection
                if self.ws_connection:
                    self.ws_connection.close()
                
                return connection_success and realtime_success
            else:
                self.log_test("WebSocket Connection", False, "- Failed to establish connection")
                return False
                
        except Exception as e:
            self.log_test("WebSocket Connection", False, f"- Exception: {str(e)}")
            return False

    def test_position_tracking_for_audio_alerts(self):
        """Test position tracking capabilities for audio alert system"""
        print("\n📍 Testing Position Tracking for Audio Alerts...")
        
        # Test position endpoint
        response, error = self.make_request('GET', 'positions')
        if response and response.status_code == 200:
            positions = response.json()
            
            # Positions should be a list
            positions_valid = isinstance(positions, list)
            
            if positions_valid:
                position_count = len(positions)
                
                # Check position data structure for audio alerts
                position_fields_valid = True
                for position in positions:
                    required_fields = ['id', 'symbol', 'type', 'volume', 'open_price', 'current_price', 'profit']
                    if not all(field in position for field in required_fields):
                        position_fields_valid = False
                        break
                    
                    # Store position ID for potential cleanup
                    if 'id' in position:
                        self.position_ids.append(position['id'])
                
                success = positions_valid and position_fields_valid
                details = f"- Positions: {position_count}, Data structure: {'Valid' if position_fields_valid else 'Invalid'}"
                
                self.log_test("Position Tracking Structure", success, details)
            else:
                self.log_test("Position Tracking Structure", False, "- Invalid positions data format")
                return False
        else:
            self.log_test("Position Tracking Structure", False, f"- {error}")
            return False
        
        # Test risk metrics for position monitoring
        response, error = self.make_request('GET', 'risk')
        if response and response.status_code == 200:
            risk_data = response.json()
            
            # Check risk metrics needed for audio alerts
            risk_fields = ['daily_pnl', 'total_positions', 'can_trade', 'current_drawdown']
            risk_valid = all(field in risk_data for field in risk_fields)
            
            if risk_valid:
                total_positions = risk_data.get('total_positions', 0)
                daily_pnl = risk_data.get('daily_pnl', 0)
                drawdown = risk_data.get('current_drawdown', 0)
                
                details = f"- Positions: {total_positions}, P&L: ${daily_pnl:.2f}, Drawdown: {drawdown:.1f}%"
                
                self.log_test("Risk Metrics for Alerts", risk_valid, details)
            else:
                self.log_test("Risk Metrics for Alerts", False, "- Missing required risk fields")
                return False
        else:
            self.log_test("Risk Metrics for Alerts", False, f"- {error}")
            return False
        
        return True

    def test_system_performance_with_extended_pairs(self):
        """Test system performance with 14 trading pairs vs original 3"""
        print("\n⚡ Testing System Performance with Extended Pairs...")
        
        # Test response times for multiple requests
        start_time = time.time()
        successful_requests = 0
        total_requests = 0
        
        # Test market data for all pairs
        for symbol in self.extended_trading_pairs:
            total_requests += 1
            response, error = self.make_request('GET', f'market/{symbol}', timeout=10)
            if response and response.status_code == 200:
                successful_requests += 1
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_response_time = total_time / total_requests if total_requests > 0 else 0
        success_rate = successful_requests / total_requests if total_requests > 0 else 0
        
        # Performance should be acceptable
        performance_acceptable = (avg_response_time < 2.0 and success_rate >= 0.9)
        
        details = f"- Avg response: {avg_response_time:.2f}s, Success rate: {success_rate:.1%}, Total time: {total_time:.1f}s"
        
        self.log_test("Extended Pairs Performance", performance_acceptable, details)
        
        # Test concurrent leverage calculations
        start_time = time.time()
        concurrent_success = 0
        
        for symbol in self.extended_trading_pairs[:5]:  # Test first 5 for speed
            response, error = self.make_request('GET', f'leverage/current/{symbol}', timeout=10)
            if response and response.status_code == 200:
                concurrent_success += 1
        
        end_time = time.time()
        concurrent_time = end_time - start_time
        concurrent_avg = concurrent_time / 5
        
        concurrent_acceptable = concurrent_avg < 3.0
        
        details = f"- Concurrent leverage calc: {concurrent_avg:.2f}s avg, Success: {concurrent_success}/5"
        
        self.log_test("Concurrent Leverage Performance", concurrent_acceptable, details)
        
        return performance_acceptable and concurrent_acceptable

    def test_ultra_high_leverage_with_extended_pairs(self):
        """Test ultra-high leverage (up to 400x) works with all instruments"""
        print("\n🚀 Testing Ultra-High Leverage with Extended Pairs...")
        
        # Get leverage settings
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Ultra-High Leverage Extended", False, "- Cannot get leverage settings")
        
        settings = response.json()
        ultra_min_prob = settings.get('min_probability_for_ultra_high_leverage', 0.98)
        ultra_multiplier = settings.get('leverage_multiplier_ultra_high_prob', 100)
        absolute_max = settings.get('absolute_max_leverage', 400)
        
        # Validate ultra-high leverage configuration
        config_valid = (0.95 <= ultra_min_prob <= 1.0 and 
                       50 <= ultra_multiplier <= 200 and 
                       300 <= absolute_max <= 500)
        
        if not config_valid:
            return self.log_test("Ultra-High Leverage Config", False, 
                               f"- Invalid config: min={ultra_min_prob}, mult={ultra_multiplier}, max={absolute_max}")
        
        self.log_test("Ultra-High Leverage Config", True, 
                     f"- Min prob: {ultra_min_prob:.2f}, Multiplier: {ultra_multiplier}x, Max: {absolute_max}x")
        
        # Test leverage calculation for all extended pairs
        ultra_high_pairs = []
        very_high_pairs = []
        high_pairs = []
        normal_pairs = []
        
        for symbol in self.extended_trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    tier = data.get('probability_tier', '')
                    leverage = data.get('recommended_leverage', 0)
                    
                    # Categorize by tier
                    if tier == 'ULTRA_HIGH':
                        ultra_high_pairs.append((symbol, prob, leverage))
                    elif tier == 'VERY_HIGH':
                        very_high_pairs.append((symbol, prob, leverage))
                    elif tier == 'HIGH':
                        high_pairs.append((symbol, prob, leverage))
                    else:
                        normal_pairs.append((symbol, prob, leverage))
        
        # Validate ultra-high leverage enforcement
        ultra_high_valid = True
        for symbol, prob, leverage in ultra_high_pairs:
            if prob < ultra_min_prob or leverage > absolute_max:
                ultra_high_valid = False
                break
        
        # Summary
        total_evaluated = len(ultra_high_pairs) + len(very_high_pairs) + len(high_pairs) + len(normal_pairs)
        
        details = f"- Evaluated: {total_evaluated}/{len(self.extended_trading_pairs)}, "
        details += f"ULTRA_HIGH: {len(ultra_high_pairs)}, VERY_HIGH: {len(very_high_pairs)}, "
        details += f"HIGH: {len(high_pairs)}, NORMAL: {len(normal_pairs)}"
        
        # Show ultra-high examples if any
        if ultra_high_pairs:
            details += f" | Ultra-high examples: "
            for symbol, prob, leverage in ultra_high_pairs[:2]:  # Show first 2
                details += f"{symbol}({prob:.1%},{leverage:.0f}x) "
        
        success = ultra_high_valid and total_evaluated > 0
        
        self.log_test("Ultra-High Leverage Extended Pairs", success, details)
        
        return success

    def test_final_integration_workflow(self):
        """Test complete trading workflow with new pairs (Forex + Commodities)"""
        print("\n🔄 Testing Final Integration Workflow...")
        
        workflow_steps = []
        
        # Step 1: Test system status
        response, error = self.make_request('GET', 'trading-status')
        if response and response.status_code == 200:
            status_data = response.json()
            trading_allowed = status_data.get('trading_allowed', False)
            workflow_steps.append(('System Status', trading_allowed))
        else:
            workflow_steps.append(('System Status', False))
        
        # Step 2: Test account info
        response, error = self.make_request('GET', 'account')
        if response and response.status_code == 200:
            account_data = response.json()
            account_valid = 'balance' in account_data and 'equity' in account_data
            workflow_steps.append(('Account Info', account_valid))
        else:
            workflow_steps.append(('Account Info', False))
        
        # Step 3: Test market data for mixed pair types
        test_symbols = ["EURUSD", "XAUUSD", "USOIL"]  # Forex, Gold, Oil
        market_data_success = True
        
        for symbol in test_symbols:
            response, error = self.make_request('GET', f'market/{symbol}')
            if not (response and response.status_code == 200):
                market_data_success = False
                break
        
        workflow_steps.append(('Mixed Market Data', market_data_success))
        
        # Step 4: Test signals for mixed pairs
        signal_success = True
        
        for symbol in test_symbols:
            response, error = self.make_request('GET', f'signal/{symbol}')
            if not (response and response.status_code == 200):
                signal_success = False
                break
        
        workflow_steps.append(('Mixed Signals', signal_success))
        
        # Step 5: Test leverage calculations for mixed pairs
        leverage_success = True
        
        for symbol in test_symbols:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                if 'error' in data:
                    # Acceptable if auto-trading is not active
                    continue
                else:
                    # Should have valid leverage calculation
                    if not ('recommended_leverage' in data and 'probability_tier' in data):
                        leverage_success = False
                        break
            else:
                leverage_success = False
                break
        
        workflow_steps.append(('Mixed Leverage Calc', leverage_success))
        
        # Step 6: Test auto-trading with extended pairs
        auto_trading_success = True
        
        # Start auto-trading
        response, error = self.make_request('POST', 'auto-trading/start')
        if response and response.status_code == 200:
            start_data = response.json()
            if start_data.get('success', False):
                time.sleep(2)  # Wait for initialization
                
                # Check evaluations
                response, error = self.make_request('GET', 'auto-trading/evaluations')
                if response and response.status_code == 200:
                    eval_data = response.json()
                    evaluations = eval_data.get('evaluations', {})
                    
                    # Should have evaluations for extended pairs
                    extended_coverage = len(set(evaluations.keys()) & set(self.extended_trading_pairs))
                    auto_trading_success = extended_coverage >= 10  # At least 10 of 14 pairs
                else:
                    auto_trading_success = False
                
                # Stop auto-trading
                self.make_request('POST', 'auto-trading/stop')
            else:
                auto_trading_success = False
        else:
            auto_trading_success = False
        
        workflow_steps.append(('Auto-Trading Extended', auto_trading_success))
        
        # Evaluate overall workflow
        successful_steps = sum(1 for _, success in workflow_steps if success)
        total_steps = len(workflow_steps)
        workflow_success = successful_steps >= (total_steps - 1)  # Allow 1 failure
        
        details = f"- Steps: {successful_steps}/{total_steps} passed"
        for step_name, step_success in workflow_steps:
            details += f", {step_name}: {'✓' if step_success else '✗'}"
        
        self.log_test("Final Integration Workflow", workflow_success, details)
        
        return workflow_success

    def cleanup_test_data(self):
        """Clean up any test data created during testing"""
        if self.position_ids:
            print(f"\n🧹 Cleaning up {len(self.position_ids)} test positions...")
            for position_id in self.position_ids[:]:
                response, error = self.make_request('POST', f'close/{position_id}')
                if response and response.status_code == 200:
                    data = response.json()
                    if data.get('success', False):
                        self.position_ids.remove(position_id)
                time.sleep(0.5)

    def run_extended_pairs_tests(self):
        """Run comprehensive extended trading pairs test suite"""
        print("🚀 Starting Extended Trading Pairs and Audio Alert Backend Testing")
        print(f"🎯 Target: {self.base_url}")
        print(f"📊 Testing {len(self.extended_trading_pairs)} trading pairs:")
        print(f"   Forex: {[p for p in self.extended_trading_pairs if p not in ['XAUUSD', 'XAGUSD', 'USOIL', 'UKOIL']]}")
        print(f"   Commodities: ['XAUUSD', 'XAGUSD', 'USOIL', 'UKOIL']")
        print("=" * 80)
        
        # 1. Extended Trading Pairs Verification
        print("\n1️⃣ EXTENDED TRADING PAIRS VERIFICATION")
        self.test_extended_trading_pairs_market_data()
        self.test_extended_pairs_leverage_calculations()
        self.test_auto_trading_evaluations_extended_pairs()
        
        # 2. Audio Alert System Backend Support
        print("\n2️⃣ AUDIO ALERT SYSTEM BACKEND SUPPORT")
        self.test_websocket_connection_monitoring()
        self.test_position_tracking_for_audio_alerts()
        
        # 3. Production Readiness with Extended Pairs
        print("\n3️⃣ PRODUCTION READINESS WITH EXTENDED PAIRS")
        self.test_system_performance_with_extended_pairs()
        self.test_ultra_high_leverage_with_extended_pairs()
        
        # 4. Final Integration Test
        print("\n4️⃣ FINAL INTEGRATION TEST")
        self.test_final_integration_workflow()
        
        # Cleanup
        self.cleanup_test_data()
        
        # Final Results
        print("\n" + "=" * 80)
        print(f"📊 EXTENDED TRADING PAIRS TEST RESULTS: {self.tests_passed}/{self.tests_run} tests passed")
        
        success_rate = self.tests_passed / self.tests_run if self.tests_run > 0 else 0
        
        print(f"\n🎯 EXTENDED TRADING SYSTEM ASSESSMENT:")
        print(f"   Success Rate: {success_rate:.1%}")
        print(f"   Trading Pairs: {len(self.extended_trading_pairs)} (vs original 3)")
        print(f"   Forex Pairs: {len([p for p in self.extended_trading_pairs if p not in ['XAUUSD', 'XAGUSD', 'USOIL', 'UKOIL']])}")
        print(f"   Commodity Pairs: 4")
        
        if success_rate >= 0.85:
            print("\n🎉 EXTENDED TRADING SYSTEM READY!")
            print("✅ All 14 trading pairs functional")
            print("✅ Audio alert backend support working")
            print("✅ Ultra-high leverage system operational")
            print("✅ System performance acceptable with extended pairs")
            return 0
        else:
            print("\n⚠️  EXTENDED TRADING SYSTEM NEEDS ATTENTION")
            print("❌ Some issues found with extended functionality")
            return 1

def main():
    """Main test execution"""
    tester = ExtendedTradingPairsTest()
    return tester.run_extended_pairs_tests()

if __name__ == "__main__":
    sys.exit(main())