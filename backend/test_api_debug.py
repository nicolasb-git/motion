#!/usr/bin/env python3
"""
Test backend API with simulated temperature
"""

import requests
import json

def test_api_with_simulated_temp():
    """Test API endpoints"""
    
    print("Testing Backend API")
    print("=" * 30)
    
    base_url = "http://localhost:8080"
    
    # Test status endpoint
    print("\n1. Testing /status endpoint:")
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   SUCCESS: Status endpoint responded")
            print(f"   Response keys: {list(data.keys())}")
            
            if 'temperature_celsius' in data:
                temp_c = data['temperature_celsius']
                temp_f = data['temperature_fahrenheit']
                print(f"   TEMPERATURE: {temp_c}C ({temp_f}F)")
                
                if temp_c is None:
                    print("   WARNING: Temperature is None")
                else:
                    print("   SUCCESS: Temperature data is present")
            else:
                print("   ERROR: No temperature_celsius in response")
        else:
            print(f"   ERROR: Status code {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ERROR: {e}")
    
    # Test temperature endpoint
    print("\n2. Testing /temperature endpoint:")
    try:
        response = requests.get(f"{base_url}/temperature", timeout=5)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   SUCCESS: Temperature endpoint responded")
            print(f"   Response: {json.dumps(data, indent=2)}")
            
            if data.get('status') == 'success':
                temp_c = data['temperature_celsius']
                temp_f = data['temperature_fahrenheit']
                print(f"   TEMPERATURE: {temp_c}C ({temp_f}F)")
            else:
                print(f"   ERROR: {data.get('message', 'Unknown error')}")
        else:
            print(f"   ERROR: Status code {response.status_code}")
    except Exception as e:
        print(f"   ERROR: {e}")

if __name__ == "__main__":
    test_api_with_simulated_temp()
