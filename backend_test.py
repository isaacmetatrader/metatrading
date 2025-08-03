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
                required_fields = ['symbol', 'signal', 'strength', 'rsi_value', 'macd_value', 'chaikin_value']
                success = all(field in data for field in required_fields)
                if success:
                    signal = data['signal']
                    strength = data['strength']
                    signal_counts[signal] = signal_counts.get(signal, 0) + 1
                    
                    # Validate signal values
                    if signal not in ['BUY', 'SELL', 'HOLD']:
                        success = False
                        details = f"- Invalid signal: {signal}"
                        all_success = False
                    elif not (0 <= strength <= 1):
                        success = False
                        details = f"- Invalid strength: {strength}"
                        all_success = False
                    else:
                        details = f"- {symbol}: {signal} (Strength: {strength:.2f})"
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
            else:
                success = False
            
            if not success:
                all_success = False
            
            details = f"- Status: {response.status_code if response else 'No response'}"
            self.log_test(test_name, success, details)
        
        return all_success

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
        
        # Try to open multiple positions to test max position limit
        positions_opened = 0
        max_attempts = 5  # Try to open more than the 3 position limit
        
        for i in range(max_attempts):
            symbol = self.trading_pairs[i % len(self.trading_pairs)]
            response, error = self.make_request('POST', f'trade/{symbol}?force=true')
            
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
                    if 'risk' in message.lower() or 'limit' in message.lower():
                        break
        
        # Check final position count
        response, error = self.make_request('GET', 'risk')
        if response and response.status_code == 200:
            final_risk_data = response.json()
            final_positions = final_risk_data.get('total_positions', 0)
            
            # Risk management should prevent more than 3 positions
            success = final_positions <= 3
            details = f"- Opened {positions_opened} positions, Final count: {final_positions}/3"
            
            if final_positions > 3:
                details += " [RISK MANAGEMENT FAILED]"
            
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