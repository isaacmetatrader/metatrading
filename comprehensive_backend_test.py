#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Production Deployment
Focus on ultra-high leverage and complete system integration
"""

import requests
import sys
import json
from datetime import datetime
import time

class ComprehensiveBackendTester:
    def __init__(self, base_url="http://localhost:8001"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.trading_pairs = ["USDJPY", "EURUSD", "GBPUSD"]
        self.critical_issues = []
        self.minor_issues = []

    def log_test(self, name, success, details="", critical=False):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
            if critical:
                self.critical_issues.append(f"{name}: {details}")
            else:
                self.minor_issues.append(f"{name}: {details}")
        return success

    def make_request(self, method, endpoint, data=None, expected_status=200):
        """Make HTTP request and return response"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            else:
                return None, f"Unsupported method: {method}"
            
            success = response.status_code == expected_status
            return response, "" if success else f"Expected {expected_status}, got {response.status_code}"
            
        except requests.exceptions.RequestException as e:
            return None, f"Request failed: {str(e)}"

    def test_core_api_functionality(self):
        """Test core API endpoints"""
        print("\n📡 Testing Core API Functionality...")
        
        # Test API root
        response, error = self.make_request('GET', '')
        if response and response.status_code == 200:
            data = response.json()
            success = "message" in data and "status" in data and data.get("status") == "active"
            self.log_test("API Root", success, f"- Status: {data.get('status', 'unknown')}", critical=True)
        else:
            self.log_test("API Root", False, f"- {error}", critical=True)
        
        # Test MT5 connection
        response, error = self.make_request('POST', 'connect')
        if response and response.status_code == 200:
            data = response.json()
            success = data.get('connected', False)
            self.log_test("MT5 Connection", success, f"- Connected: {success}", critical=True)
        else:
            self.log_test("MT5 Connection", False, f"- {error}", critical=True)
        
        # Test account info
        response, error = self.make_request('GET', 'account')
        if response and response.status_code == 200:
            data = response.json()
            required_fields = ['login', 'balance', 'equity', 'currency']
            success = all(field in data for field in required_fields)
            self.log_test("Account Info", success, f"- Balance: ${data.get('balance', 0):,.2f}", critical=True)
        else:
            self.log_test("Account Info", False, f"- {error}", critical=True)

    def test_ultra_high_leverage_system(self):
        """Test ultra-high leverage system comprehensively"""
        print("\n🚀 Testing Ultra-High Leverage System...")
        
        # Test 1: Configuration retrieval
        response, error = self.make_request('GET', 'leverage/settings')
        if response and response.status_code == 200:
            data = response.json()
            ultra_fields = [
                'min_probability_for_ultra_high_leverage',
                'leverage_multiplier_ultra_high_prob',
                'absolute_max_leverage'
            ]
            success = all(field in data for field in ultra_fields)
            
            if success:
                ultra_min = data.get('min_probability_for_ultra_high_leverage', 0)
                ultra_mult = data.get('leverage_multiplier_ultra_high_prob', 0)
                abs_max = data.get('absolute_max_leverage', 0)
                
                # Validate ultra-high leverage parameters
                params_valid = (0.9 <= ultra_min <= 1.0 and 
                               1.0 <= ultra_mult <= 200.0 and 
                               100.0 <= abs_max <= 500.0)
                
                if params_valid:
                    details = f"- Ultra Min: {ultra_min:.2f}, Mult: {ultra_mult}x, Max: {abs_max}x"
                else:
                    success = False
                    details = f"- Invalid parameters: Min={ultra_min}, Mult={ultra_mult}, Max={abs_max}"
            else:
                details = f"- Missing ultra-high leverage fields"
            
            self.log_test("Ultra-High Config", success, details, critical=True)
        else:
            self.log_test("Ultra-High Config", False, f"- {error}", critical=True)
        
        # Test 2: Ultra-high leverage calculation
        ultra_high_found = False
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    tier = data.get('probability_tier', '')
                    leverage = data.get('recommended_leverage', 0)
                    
                    # Check for ultra-high tier
                    if tier == 'ULTRA_HIGH':
                        ultra_high_found = True
                        # Validate ultra-high leverage is applied correctly
                        leverage_valid = 50.0 <= leverage <= 400.0
                        prob_valid = prob >= 0.98
                        
                        success = leverage_valid and prob_valid
                        details = f"- {symbol}: Prob={prob:.1%}, Leverage={leverage:.1f}x"
                        
                        if not leverage_valid:
                            details += " [Invalid leverage range]"
                        if not prob_valid:
                            details += " [Probability below 98%]"
                        
                        self.log_test(f"Ultra-High Leverage ({symbol})", success, details, critical=True)
        
        if not ultra_high_found:
            self.log_test("Ultra-High Tier Detection", True, "- No ultra-high probability trades found (acceptable)")

    def test_auto_trading_integration(self):
        """Test complete auto-trading system integration"""
        print("\n🤖 Testing Auto-Trading Integration...")
        
        # Test auto-trading start
        response, error = self.make_request('POST', 'auto-trading/start')
        if response and response.status_code == 200:
            data = response.json()
            start_success = data.get('success', False)
            self.log_test("Auto-Trading Start", start_success, f"- Started: {start_success}", critical=True)
        else:
            self.log_test("Auto-Trading Start", False, f"- {error}", critical=True)
            return
        
        # Wait for initialization
        time.sleep(2)
        
        # Test auto-trading status
        response, error = self.make_request('GET', 'auto-trading/status')
        if response and response.status_code == 200:
            data = response.json()
            status = data.get('status', {})
            is_active = status.get('is_active', False)
            total_trades = status.get('total_auto_trades', 0)
            win_rate = status.get('auto_win_rate', 0.0)
            
            success = is_active
            details = f"- Active: {is_active}, Trades: {total_trades}, Win Rate: {win_rate:.1%}"
            self.log_test("Auto-Trading Status", success, details, critical=True)
        else:
            self.log_test("Auto-Trading Status", False, f"- {error}", critical=True)
        
        # Test evaluations
        response, error = self.make_request('GET', 'auto-trading/evaluations')
        if response and response.status_code == 200:
            data = response.json()
            evaluations = data.get('evaluations', {})
            
            # Check if we have evaluations for all trading pairs
            eval_count = len(evaluations)
            success = eval_count > 0
            
            # Check for ultra-high probability evaluations
            ultra_high_evals = 0
            for symbol, evaluation in evaluations.items():
                prob = evaluation.get('success_probability', 0)
                if prob >= 0.98:
                    ultra_high_evals += 1
            
            details = f"- Evaluations: {eval_count}/{len(self.trading_pairs)}, Ultra-High: {ultra_high_evals}"
            self.log_test("Auto-Trading Evaluations", success, details, critical=True)
        else:
            self.log_test("Auto-Trading Evaluations", False, f"- {error}", critical=True)
        
        # Test auto-trading stop
        response, error = self.make_request('POST', 'auto-trading/stop')
        if response and response.status_code == 200:
            data = response.json()
            stop_success = data.get('success', False)
            self.log_test("Auto-Trading Stop", stop_success, f"- Stopped: {stop_success}", critical=True)
        else:
            self.log_test("Auto-Trading Stop", False, f"- {error}", critical=True)

    def test_leverage_tier_system(self):
        """Test complete 4-tier leverage system"""
        print("\n⚖️ Testing 4-Tier Leverage System...")
        
        tier_counts = {'NORMAL': 0, 'HIGH': 0, 'VERY_HIGH': 0, 'ULTRA_HIGH': 0}
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    tier = data.get('probability_tier', '')
                    leverage = data.get('recommended_leverage', 0)
                    
                    # Validate tier assignment
                    if prob >= 0.98:
                        expected_tier = 'ULTRA_HIGH'
                    elif prob >= 0.90:
                        expected_tier = 'VERY_HIGH'
                    elif prob >= 0.80:
                        expected_tier = 'HIGH'
                    else:
                        expected_tier = 'NORMAL'
                    
                    tier_correct = tier == expected_tier
                    leverage_reasonable = 0.1 <= leverage <= 400.0
                    
                    success = tier_correct and leverage_reasonable
                    
                    if tier in tier_counts:
                        tier_counts[tier] += 1
                    
                    details = f"- {symbol}: Prob={prob:.1%} → {tier}, Leverage={leverage:.1f}x"
                    
                    if not tier_correct:
                        details += f" [Expected {expected_tier}]"
                        all_success = False
                    
                    if not leverage_reasonable:
                        details += " [Unreasonable leverage]"
                        all_success = False
                    
                    self.log_test(f"Tier System ({symbol})", success, details, critical=False)
        
        # Summary of tier distribution
        total_symbols = sum(tier_counts.values())
        summary = f"- Distribution: NORMAL={tier_counts['NORMAL']}, HIGH={tier_counts['HIGH']}, VERY_HIGH={tier_counts['VERY_HIGH']}, ULTRA_HIGH={tier_counts['ULTRA_HIGH']}"
        
        # System is working if we have proper tier distribution
        system_success = total_symbols == len(self.trading_pairs) and all_success
        
        self.log_test("4-Tier Leverage System", system_success, summary, critical=True)

    def test_market_data_and_signals(self):
        """Test market data and trading signals"""
        print("\n📊 Testing Market Data & Signals...")
        
        all_success = True
        
        for symbol in self.trading_pairs:
            # Test market data
            response, error = self.make_request('GET', f'market/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                required_fields = ['symbol', 'bid', 'ask', 'spread', 'timestamp']
                success = all(field in data for field in required_fields)
                
                if success:
                    bid = data.get('bid', 0)
                    ask = data.get('ask', 0)
                    spread = data.get('spread', 0)
                    
                    # Validate market data
                    data_valid = bid > 0 and ask > 0 and ask > bid and spread > 0
                    success = data_valid
                    
                    details = f"- {symbol}: Bid={bid:.4f}, Ask={ask:.4f}, Spread={spread*10000:.1f}pips"
                else:
                    details = f"- Missing required fields"
                    all_success = False
                
                self.log_test(f"Market Data ({symbol})", success, details, critical=True)
            else:
                self.log_test(f"Market Data ({symbol})", False, f"- {error}", critical=True)
                all_success = False
            
            # Test trading signals
            response, error = self.make_request('GET', f'signal/{symbol}')
            if response and response.status_code == 200:
                data = response.json()
                required_fields = ['symbol', 'signal', 'confidence']
                success = all(field in data for field in required_fields)
                
                if success:
                    signal = data.get('signal', '')
                    confidence = data.get('confidence', 0)
                    
                    # Validate signal
                    signal_valid = signal in ['BUY', 'SELL', 'HOLD'] and 0 <= confidence <= 1
                    success = signal_valid
                    
                    details = f"- {symbol}: {signal} (Confidence: {confidence:.1%})"
                else:
                    details = f"- Missing required fields"
                    all_success = False
                
                self.log_test(f"Trading Signal ({symbol})", success, details, critical=False)
            else:
                self.log_test(f"Trading Signal ({symbol})", False, f"- {error}", critical=True)
                all_success = False

    def test_risk_management(self):
        """Test risk management system"""
        print("\n🛡️ Testing Risk Management...")
        
        response, error = self.make_request('GET', 'risk')
        if response and response.status_code == 200:
            data = response.json()
            required_fields = ['daily_pnl', 'total_positions', 'can_trade', 'current_drawdown']
            success = all(field in data for field in required_fields)
            
            if success:
                daily_pnl = data.get('daily_pnl', 0)
                positions = data.get('total_positions', 0)
                can_trade = data.get('can_trade', True)
                drawdown = data.get('current_drawdown', 0)
                
                # Validate risk parameters
                risk_valid = (positions <= 3 and  # Max positions
                             drawdown <= 20 and  # Reasonable drawdown
                             isinstance(can_trade, bool))
                
                success = risk_valid
                details = f"- P&L: ${daily_pnl:.2f}, Positions: {positions}/3, Drawdown: {drawdown:.1f}%, Can Trade: {can_trade}"
                
                if not risk_valid:
                    details += " [Risk parameters invalid]"
            else:
                details = f"- Missing required fields"
            
            self.log_test("Risk Management", success, details, critical=True)
        else:
            self.log_test("Risk Management", False, f"- {error}", critical=True)

    def test_system_stability(self):
        """Test system stability under load"""
        print("\n⚡ Testing System Stability...")
        
        # Test multiple rapid requests
        rapid_requests = 0
        successful_requests = 0
        
        for i in range(10):
            response, error = self.make_request('GET', 'account')
            rapid_requests += 1
            if response and response.status_code == 200:
                successful_requests += 1
            time.sleep(0.1)  # Small delay
        
        stability_ratio = successful_requests / rapid_requests
        success = stability_ratio >= 0.8  # 80% success rate minimum
        
        details = f"- Rapid requests: {successful_requests}/{rapid_requests} ({stability_ratio:.1%})"
        
        self.log_test("System Stability", success, details, critical=True)

    def run_comprehensive_tests(self):
        """Run comprehensive backend test suite"""
        print("🚀 Starting Comprehensive Backend Testing for Production Deployment")
        print(f"🎯 Target: {self.base_url}")
        print("=" * 80)
        
        # Core functionality tests
        self.test_core_api_functionality()
        
        # Ultra-high leverage system tests (PRIORITY)
        self.test_ultra_high_leverage_system()
        
        # Auto-trading integration tests
        self.test_auto_trading_integration()
        
        # Complete leverage tier system
        self.test_leverage_tier_system()
        
        # Market data and signals
        self.test_market_data_and_signals()
        
        # Risk management
        self.test_risk_management()
        
        # System stability
        self.test_system_stability()
        
        # Final Results
        print("\n" + "=" * 80)
        print(f"📊 COMPREHENSIVE TEST RESULTS: {self.tests_passed}/{self.tests_run} tests passed")
        
        # Report critical issues
        if self.critical_issues:
            print(f"\n🚨 CRITICAL ISSUES ({len(self.critical_issues)}):")
            for issue in self.critical_issues:
                print(f"   ❌ {issue}")
        
        # Report minor issues
        if self.minor_issues:
            print(f"\n⚠️  MINOR ISSUES ({len(self.minor_issues)}):")
            for issue in self.minor_issues[:5]:  # Show only first 5
                print(f"   ⚠️  {issue}")
            if len(self.minor_issues) > 5:
                print(f"   ... and {len(self.minor_issues) - 5} more minor issues")
        
        # Overall assessment
        critical_passed = len(self.critical_issues) == 0
        overall_success_rate = self.tests_passed / self.tests_run
        
        print(f"\n🎯 PRODUCTION READINESS ASSESSMENT:")
        print(f"   Critical Issues: {'✅ NONE' if critical_passed else '❌ ' + str(len(self.critical_issues))}")
        print(f"   Success Rate: {overall_success_rate:.1%}")
        print(f"   Ultra-High Leverage: {'✅ READY' if critical_passed else '❌ ISSUES FOUND'}")
        
        if critical_passed and overall_success_rate >= 0.85:
            print("\n🎉 SYSTEM READY FOR PRODUCTION DEPLOYMENT!")
            print("✅ Ultra-high leverage system is functional")
            print("✅ Auto-trading integration working")
            print("✅ All critical systems operational")
            return 0
        else:
            print("\n⚠️  SYSTEM NOT READY FOR PRODUCTION")
            print("❌ Critical issues must be resolved before deployment")
            return 1

def main():
    """Main test execution"""
    tester = ComprehensiveBackendTester()
    return tester.run_comprehensive_tests()

if __name__ == "__main__":
    sys.exit(main())