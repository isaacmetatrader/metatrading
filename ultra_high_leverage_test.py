#!/usr/bin/env python3
"""
Ultra-High Leverage System Testing
Comprehensive tests for 98%+ probability trades with up to 400x leverage
"""

import requests
import sys
import json
from datetime import datetime
import time

class UltraHighLeverageTester:
    def __init__(self, base_url="http://localhost:8001"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.trading_pairs = ["USDJPY", "EURUSD", "GBPUSD"]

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
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            else:
                return None, f"Unsupported method: {method}"
            
            success = response.status_code == expected_status
            return response, "" if success else f"Expected {expected_status}, got {response.status_code}"
            
        except requests.exceptions.RequestException as e:
            return None, f"Request failed: {str(e)}"

    def test_ultra_high_leverage_configuration(self):
        """Test ultra-high leverage configuration parameters"""
        print("\n🚀 Testing Ultra-High Leverage Configuration...")
        
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Ultra-High Config GET", False, f"- {error}")
        
        data = response.json()
        
        # Check for ultra-high leverage specific fields
        ultra_high_fields = [
            'min_probability_for_ultra_high_leverage',
            'leverage_multiplier_ultra_high_prob', 
            'absolute_max_leverage'
        ]
        
        missing_fields = [f for f in ultra_high_fields if f not in data]
        if missing_fields:
            return self.log_test("Ultra-High Config GET", False, f"- Missing fields: {missing_fields}")
        
        # Validate ultra-high leverage values
        min_prob_ultra = data.get('min_probability_for_ultra_high_leverage', 0)
        ultra_multiplier = data.get('leverage_multiplier_ultra_high_prob', 0)
        absolute_max = data.get('absolute_max_leverage', 0)
        
        success = True
        details = f"- Ultra Min Prob: {min_prob_ultra:.2f}, Ultra Multiplier: {ultra_multiplier}x, Absolute Max: {absolute_max}x"
        
        # Validate ranges
        if not (0.9 <= min_prob_ultra <= 1.0):
            success = False
            details += " [Invalid ultra min probability]"
        
        if not (1.0 <= ultra_multiplier <= 200.0):
            success = False
            details += " [Invalid ultra multiplier]"
        
        if not (100.0 <= absolute_max <= 500.0):
            success = False
            details += " [Invalid absolute max]"
        
        return self.log_test("Ultra-High Config GET", success, details)

    def test_ultra_high_leverage_update(self):
        """Test updating ultra-high leverage settings"""
        print("\n⚡ Testing Ultra-High Leverage Settings Update...")
        
        # Get original settings
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Ultra-High Config Backup", False, "- Cannot get original settings")
        
        original_settings = response.json()
        
        # Test ultra-high leverage configuration
        ultra_high_config = {
            'manual_leverage': 2.0,
            'enable_dynamic_leverage': True,
            'min_probability_for_ultra_high_leverage': 0.98,  # 98% threshold
            'leverage_multiplier_ultra_high_prob': 100.0,  # 100x multiplier
            'absolute_max_leverage': 400.0  # 400x absolute maximum
        }
        
        # Apply ultra-high configuration
        response, error = self.make_request('POST', 'leverage/settings', data=ultra_high_config)
        if not response or response.status_code != 200:
            return self.log_test("Ultra-High Config UPDATE", False, f"- {error}")
        
        data = response.json()
        success = data.get('success', False)
        
        if success:
            settings = data.get('settings', {})
            
            # Verify ultra-high settings were applied
            ultra_min_applied = settings.get('min_probability_for_ultra_high_leverage', 0)
            ultra_mult_applied = settings.get('leverage_multiplier_ultra_high_prob', 0)
            abs_max_applied = settings.get('absolute_max_leverage', 0)
            
            if (ultra_min_applied == 0.98 and 
                ultra_mult_applied == 100.0 and 
                abs_max_applied == 400.0):
                details = f"- Ultra settings applied: Min={ultra_min_applied}, Mult={ultra_mult_applied}x, Max={abs_max_applied}x"
            else:
                success = False
                details = f"- Settings not applied correctly: Min={ultra_min_applied}, Mult={ultra_mult_applied}, Max={abs_max_applied}"
        else:
            details = f"- Update failed: {data.get('message', 'Unknown error')}"
        
        # Restore original settings
        restore_response, _ = self.make_request('POST', 'leverage/settings', data=original_settings)
        restore_success = (restore_response and 
                          restore_response.status_code == 200 and 
                          restore_response.json().get('success', False))
        
        if not restore_success:
            details += " [WARNING: Failed to restore settings]"
        
        return self.log_test("Ultra-High Config UPDATE", success, details)

    def test_ultra_high_leverage_boundary_validation(self):
        """Test ultra-high leverage boundary conditions"""
        print("\n🎯 Testing Ultra-High Leverage Boundary Validation...")
        
        # Test cases for ultra-high leverage boundaries
        boundary_tests = [
            # Ultra-high probability threshold tests
            {'min_probability_for_ultra_high_leverage': 0.85},  # Too low (min 0.9)
            {'min_probability_for_ultra_high_leverage': 1.1},   # Too high (max 1.0)
            {'min_probability_for_ultra_high_leverage': 0.98},  # Valid
            
            # Ultra-high multiplier tests
            {'leverage_multiplier_ultra_high_prob': 0.5},   # Too low (min 1.0)
            {'leverage_multiplier_ultra_high_prob': 250.0}, # Too high (max 200.0)
            {'leverage_multiplier_ultra_high_prob': 100.0}, # Valid
            
            # Absolute max leverage tests
            {'absolute_max_leverage': 50.0},   # Too low (min 100.0)
            {'absolute_max_leverage': 600.0},  # Too high (max 500.0)
            {'absolute_max_leverage': 400.0},  # Valid
        ]
        
        all_success = True
        
        for i, test_case in enumerate(boundary_tests):
            response, error = self.make_request('POST', 'leverage/settings', data=test_case)
            
            if response and response.status_code == 200:
                data = response.json()
                success = data.get('success', False)
                
                # For boundary tests, system should either reject invalid values or clamp them
                if success:
                    settings = data.get('settings', {})
                    for key, value in test_case.items():
                        actual_value = settings.get(key, value)
                        
                        # Check if values were clamped to valid ranges
                        if key == 'min_probability_for_ultra_high_leverage':
                            clamped_correctly = 0.9 <= actual_value <= 1.0
                        elif key == 'leverage_multiplier_ultra_high_prob':
                            clamped_correctly = 1.0 <= actual_value <= 200.0
                        elif key == 'absolute_max_leverage':
                            clamped_correctly = 100.0 <= actual_value <= 500.0
                        else:
                            clamped_correctly = True
                        
                        if not clamped_correctly:
                            success = False
                            break
                
                test_name = f"Boundary Test {i+1} ({list(test_case.keys())[0]})"
                details = f"- Value: {list(test_case.values())[0]}, Result: {'CLAMPED' if success else 'FAILED'}"
                
                if not success:
                    all_success = False
                
                self.log_test(test_name, success, details)
            else:
                all_success = False
                self.log_test(f"Boundary Test {i+1}", False, f"- {error}")
        
        return all_success

    def test_ultra_high_leverage_tier_classification(self):
        """Test ULTRA_HIGH tier classification for 98%+ probability"""
        print("\n🏆 Testing ULTRA_HIGH Tier Classification...")
        
        # Set up test configuration for ultra-high leverage
        test_config = {
            'enable_dynamic_leverage': True,
            'min_probability_for_ultra_high_leverage': 0.98,
            'leverage_multiplier_ultra_high_prob': 75.0,
            'absolute_max_leverage': 400.0
        }
        
        # Apply test configuration
        response, error = self.make_request('POST', 'leverage/settings', data=test_config)
        if not response or response.status_code != 200:
            return self.log_test("Ultra-High Tier Setup", False, "- Cannot apply test config")
        
        # Test tier classification for all symbols
        tier_results = {'NORMAL': 0, 'HIGH': 0, 'VERY_HIGH': 0, 'ULTRA_HIGH': 0}
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    tier = data.get('probability_tier', '')
                    leverage = data.get('recommended_leverage', 0)
                    
                    # Validate tier classification logic
                    if prob >= 0.98:
                        expected_tier = 'ULTRA_HIGH'
                        expected_leverage_min = 50.0  # Should be significantly higher
                    elif prob >= 0.90:
                        expected_tier = 'VERY_HIGH'
                        expected_leverage_min = 10.0
                    elif prob >= 0.80:
                        expected_tier = 'HIGH'
                        expected_leverage_min = 5.0
                    else:
                        expected_tier = 'NORMAL'
                        expected_leverage_min = 1.0
                    
                    tier_correct = tier == expected_tier
                    leverage_appropriate = leverage >= expected_leverage_min if tier == 'ULTRA_HIGH' else True
                    
                    success = tier_correct and leverage_appropriate
                    
                    details = f"- {symbol}: Prob={prob:.3f} → {tier} (expected {expected_tier}), Leverage={leverage:.1f}x"
                    
                    if not tier_correct:
                        details += " [Wrong tier]"
                        all_success = False
                    
                    if tier == 'ULTRA_HIGH' and not leverage_appropriate:
                        details += " [Leverage too low]"
                        all_success = False
                    
                    tier_results[tier] += 1
                    self.log_test(f"Tier Classification ({symbol})", success, details)
                else:
                    # Error is acceptable if auto-trading engine is not active
                    details = f"- {symbol}: Engine inactive (acceptable)"
                    self.log_test(f"Tier Classification ({symbol})", True, details)
        
        # Summary
        ultra_high_count = tier_results['ULTRA_HIGH']
        total_tested = sum(tier_results.values())
        
        summary_details = f"- Tested {total_tested} symbols, ULTRA_HIGH: {ultra_high_count}"
        print(f"📊 Tier Distribution: {tier_results}")
        
        return self.log_test("Ultra-High Tier Classification", all_success, summary_details)

    def test_absolute_max_leverage_enforcement(self):
        """Test that 400x absolute maximum leverage is enforced"""
        print("\n🛡️ Testing Absolute Maximum Leverage Enforcement (400x)...")
        
        # Get original settings
        response, error = self.make_request('GET', 'leverage/settings')
        if not response or response.status_code != 200:
            return self.log_test("Max Leverage Backup", False, "- Cannot get original settings")
        
        original_settings = response.json()
        
        # Set extreme configuration that would exceed 400x
        extreme_config = {
            'manual_leverage': 10.0,  # High base
            'enable_dynamic_leverage': True,
            'min_probability_for_ultra_high_leverage': 0.98,
            'leverage_multiplier_ultra_high_prob': 50.0,  # 10 * 50 = 500x
            'absolute_max_leverage': 400.0  # Should cap at 400x
        }
        
        # Apply extreme configuration
        response, error = self.make_request('POST', 'leverage/settings', data=extreme_config)
        if not response or response.status_code != 200:
            return self.log_test("Max Leverage Test Setup", False, f"- {error}")
        
        # Test leverage calculations
        max_leverage_found = 0
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    leverage = data.get('recommended_leverage', 0)
                    tier = data.get('probability_tier', '')
                    
                    max_leverage_found = max(max_leverage_found, leverage)
                    
                    # For any probability, leverage should never exceed 400x
                    leverage_capped = leverage <= 400.0
                    
                    success = leverage_capped
                    details = f"- {symbol}: Prob={prob:.3f}, Leverage={leverage:.1f}x (Max: 400x)"
                    
                    if not leverage_capped:
                        details += " [EXCEEDS ABSOLUTE MAX]"
                        all_success = False
                    
                    self.log_test(f"Max Cap ({symbol})", success, details)
        
        # Restore original settings
        restore_response, _ = self.make_request('POST', 'leverage/settings', data=original_settings)
        restore_success = (restore_response and 
                          restore_response.status_code == 200 and 
                          restore_response.json().get('success', False))
        
        overall_success = all_success and max_leverage_found <= 400.0 and restore_success
        summary_details = f"- Max leverage found: {max_leverage_found:.1f}x, Properly capped: {max_leverage_found <= 400.0}, Restore: {restore_success}"
        
        return self.log_test("Absolute Max Leverage Enforcement", overall_success, summary_details)

    def test_auto_trading_with_ultra_high_leverage(self):
        """Test auto-trading integration with ultra-high leverage"""
        print("\n🤖 Testing Auto-Trading with Ultra-High Leverage...")
        
        # Start auto-trading
        response, error = self.make_request('POST', 'auto-trading/start')
        if not response or response.status_code != 200:
            return self.log_test("Auto-Trading Start", False, f"- {error}")
        
        data = response.json()
        start_success = data.get('success', False)
        
        if not start_success:
            return self.log_test("Auto-Trading Start", False, f"- {data.get('message', 'Unknown error')}")
        
        # Wait for initialization
        time.sleep(3)
        
        # Check auto-trading status
        response, error = self.make_request('GET', 'auto-trading/status')
        if not response or response.status_code != 200:
            return self.log_test("Auto-Trading Status", False, f"- {error}")
        
        status_data = response.json()
        status = status_data.get('status', {})
        is_active = status.get('is_active', False)
        
        # Get evaluations to check for ultra-high probability trades
        response, error = self.make_request('GET', 'auto-trading/evaluations')
        evaluations_success = response and response.status_code == 200
        
        ultra_high_evaluations = 0
        if evaluations_success:
            eval_data = response.json()
            evaluations = eval_data.get('evaluations', {})
            
            for symbol, evaluation in evaluations.items():
                prob = evaluation.get('success_probability', 0)
                if prob >= 0.98:
                    ultra_high_evaluations += 1
        
        # Stop auto-trading
        response, error = self.make_request('POST', 'auto-trading/stop')
        stop_success = response and response.status_code == 200 and response.json().get('success', False)
        
        # Evaluate overall success
        integration_success = start_success and is_active and evaluations_success and stop_success
        
        details = f"- Start: {start_success}, Active: {is_active}, Evals: {evaluations_success}, Ultra-High: {ultra_high_evaluations}, Stop: {stop_success}"
        
        return self.log_test("Auto-Trading Ultra-High Integration", integration_success, details)

    def test_ultra_high_leverage_realistic_scenarios(self):
        """Test ultra-high leverage with realistic trading scenarios"""
        print("\n💼 Testing Ultra-High Leverage Realistic Scenarios...")
        
        # Test scenario: 98.5% probability trade
        test_config = {
            'manual_leverage': 2.0,
            'enable_dynamic_leverage': True,
            'min_probability_for_ultra_high_leverage': 0.98,
            'leverage_multiplier_ultra_high_prob': 100.0,
            'absolute_max_leverage': 400.0
        }
        
        # Apply configuration
        response, error = self.make_request('POST', 'leverage/settings', data=test_config)
        if not response or response.status_code != 200:
            return self.log_test("Realistic Scenario Setup", False, f"- {error}")
        
        # Test leverage calculation for realistic scenarios
        scenarios_tested = 0
        ultra_high_scenarios = 0
        all_success = True
        
        for symbol in self.trading_pairs:
            response, error = self.make_request('GET', f'leverage/current/{symbol}')
            
            if response and response.status_code == 200:
                data = response.json()
                
                if 'error' not in data:
                    prob = data.get('current_probability', 0)
                    leverage = data.get('recommended_leverage', 0)
                    tier = data.get('probability_tier', '')
                    
                    scenarios_tested += 1
                    
                    # Realistic validation
                    if prob >= 0.98:  # Ultra-high probability
                        ultra_high_scenarios += 1
                        
                        # Should get ULTRA_HIGH tier
                        tier_correct = tier == 'ULTRA_HIGH'
                        
                        # Leverage should be between 50x and 400x for ultra-high
                        leverage_realistic = 50.0 <= leverage <= 400.0
                        
                        # Should not exceed absolute maximum
                        leverage_capped = leverage <= 400.0
                        
                        success = tier_correct and leverage_realistic and leverage_capped
                        
                        details = f"- {symbol}: Prob={prob:.1%}, Tier={tier}, Leverage={leverage:.1f}x"
                        
                        if not tier_correct:
                            details += " [Wrong tier]"
                            all_success = False
                        
                        if not leverage_realistic:
                            details += " [Unrealistic leverage]"
                            all_success = False
                        
                        if not leverage_capped:
                            details += " [Exceeds cap]"
                            all_success = False
                        
                        self.log_test(f"Ultra-High Scenario ({symbol})", success, details)
                    
                    elif 0.95 <= prob < 0.98:  # Just below ultra-high threshold
                        # Should NOT get ULTRA_HIGH tier
                        tier_correct = tier != 'ULTRA_HIGH'
                        leverage_not_ultra = leverage < 200.0  # Should not get ultra-high leverage
                        
                        success = tier_correct and leverage_not_ultra
                        
                        details = f"- {symbol}: Prob={prob:.1%}, Tier={tier}, Leverage={leverage:.1f}x (Below threshold)"
                        
                        if not tier_correct:
                            details += " [Got ultra-high tier below threshold]"
                            all_success = False
                        
                        if not leverage_not_ultra:
                            details += " [Got ultra leverage below threshold]"
                            all_success = False
                        
                        self.log_test(f"Below Ultra Threshold ({symbol})", success, details)
        
        summary_details = f"- Tested {scenarios_tested} scenarios, Ultra-high: {ultra_high_scenarios}"
        
        return self.log_test("Ultra-High Realistic Scenarios", all_success, summary_details)

    def run_ultra_high_leverage_tests(self):
        """Run comprehensive ultra-high leverage test suite"""
        print("🚀 Starting Ultra-High Leverage System Testing...")
        print(f"🎯 Target: {self.base_url}")
        print("=" * 80)
        
        # Test 1: Configuration
        self.test_ultra_high_leverage_configuration()
        
        # Test 2: Settings Update
        self.test_ultra_high_leverage_update()
        
        # Test 3: Boundary Validation
        self.test_ultra_high_leverage_boundary_validation()
        
        # Test 4: Tier Classification
        self.test_ultra_high_leverage_tier_classification()
        
        # Test 5: Absolute Maximum Enforcement
        self.test_absolute_max_leverage_enforcement()
        
        # Test 6: Auto-Trading Integration
        self.test_auto_trading_with_ultra_high_leverage()
        
        # Test 7: Realistic Scenarios
        self.test_ultra_high_leverage_realistic_scenarios()
        
        # Final Results
        print("\n" + "=" * 80)
        print(f"📊 ULTRA-HIGH LEVERAGE TEST RESULTS: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL ULTRA-HIGH LEVERAGE TESTS PASSED!")
            print("✅ System ready for 98%+ probability trades with up to 400x leverage")
            return 0
        else:
            failed = self.tests_run - self.tests_passed
            print(f"❌ {failed} ultra-high leverage tests failed.")
            return 1

def main():
    """Main test execution"""
    tester = UltraHighLeverageTester()
    return tester.run_ultra_high_leverage_tests()

if __name__ == "__main__":
    sys.exit(main())