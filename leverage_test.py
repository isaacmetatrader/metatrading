#!/usr/bin/env python3
"""
Focused test for Leverage Management API endpoints
"""

import requests
import json
import sys

def test_leverage_endpoints():
    base_url = "https://1971245c-6298-493e-bf2d-c9e76f0f86cb.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    trading_pairs = ["USDJPY", "EURUSD", "GBPUSD"]
    
    print("🔧 Testing Leverage Management Endpoints...")
    print("=" * 60)
    
    # Test 1: GET leverage settings
    print("\n1. Testing GET /api/leverage/settings")
    try:
        response = requests.get(f"{api_url}/leverage/settings", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2)}")
            
            required_fields = [
                'manual_leverage', 'max_leverage', 'enable_dynamic_leverage',
                'min_probability_for_high_leverage', 'leverage_multiplier_high_prob',
                'leverage_multiplier_very_high_prob'
            ]
            missing = [f for f in required_fields if f not in data]
            if missing:
                print(f"   ❌ Missing fields: {missing}")
            else:
                print("   ✅ All required fields present")
        else:
            print(f"   ❌ Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # Test 2: POST leverage settings update
    print("\n2. Testing POST /api/leverage/settings")
    test_settings = {
        'manual_leverage': 2.0,
        'enable_dynamic_leverage': True,
        'min_probability_for_high_leverage': 0.75
    }
    try:
        response = requests.post(f"{api_url}/leverage/settings", 
                               json=test_settings, 
                               headers={'Content-Type': 'application/json'}, 
                               timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2)}")
            if data.get('success'):
                print("   ✅ Settings updated successfully")
            else:
                print(f"   ❌ Update failed: {data.get('message')}")
        else:
            print(f"   ❌ Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # Test 3: GET current leverage for each symbol
    print("\n3. Testing GET /api/leverage/current/{symbol}")
    for symbol in trading_pairs:
        print(f"\n   Testing {symbol}:")
        try:
            response = requests.get(f"{api_url}/leverage/current/{symbol}", timeout=10)
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Response: {json.dumps(data, indent=2)}")
                
                if 'error' in data:
                    print(f"   ⚠️  Got error (may be expected): {data['error']}")
                else:
                    required_fields = [
                        'symbol', 'current_probability', 'recommended_leverage',
                        'leverage_type', 'probability_tier', 'base_leverage', 'max_leverage'
                    ]
                    missing = [f for f in required_fields if f not in data]
                    if missing:
                        print(f"   ❌ Missing fields: {missing}")
                    else:
                        prob = data.get('current_probability', 0)
                        leverage = data.get('recommended_leverage', 0)
                        tier = data.get('probability_tier', '')
                        print(f"   ✅ Probability: {prob:.3f}, Leverage: {leverage:.1f}x, Tier: {tier}")
            else:
                print(f"   ❌ Error: {response.text}")
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    # Test 4: Test invalid symbol
    print("\n4. Testing invalid symbol")
    try:
        response = requests.get(f"{api_url}/leverage/current/INVALID", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 400:
            print("   ✅ Correctly rejected invalid symbol")
        else:
            print(f"   ⚠️  Unexpected status for invalid symbol: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    print("\n" + "=" * 60)
    print("🔧 Leverage Management Testing Complete")

if __name__ == "__main__":
    test_leverage_endpoints()