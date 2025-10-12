#!/usr/bin/env python3
"""
Simple test script for the motion detection backend API
"""

import requests
import json
import time

def test_backend_api(base_url="http://localhost:8080"):
    """Test the backend API endpoints"""
    
    print("🔧 Testing Motion Detection Backend API")
    print("=" * 50)
    
    # Test status endpoint
    print("\n1. Testing /status endpoint:")
    try:
        response = requests.get(f"{base_url}/status", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Status endpoint successful")
            print(f"   Full response: {json.dumps(data, indent=2)}")
            
            # Check temperature data
            if 'temperature_celsius' in data:
                temp_c = data['temperature_celsius']
                temp_f = data['temperature_fahrenheit']
                print(f"🌡️ Temperature: {temp_c:.1f}°C ({temp_f:.1f}°F)")
            else:
                print("❌ No temperature data in status response")
        else:
            print(f"❌ Status endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - is the backend running?")
        print("   Try: cd backend && python main_picamera2.py --api-port 8080")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test temperature endpoint
    print("\n2. Testing /temperature endpoint:")
    try:
        response = requests.get(f"{base_url}/temperature", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Temperature endpoint successful")
            print(f"   Full response: {json.dumps(data, indent=2)}")
            
            if data.get('status') == 'success':
                temp_c = data['temperature_celsius']
                temp_f = data['temperature_fahrenheit']
                print(f"🌡️ Temperature: {temp_c:.1f}°C ({temp_f:.1f}°F)")
            else:
                print(f"❌ Temperature endpoint returned error: {data.get('message', 'Unknown error')}")
        else:
            print(f"❌ Temperature endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("API test completed!")

if __name__ == "__main__":
    import sys
    
    base_url = "http://localhost:8080"
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    
    print(f"Testing API at: {base_url}")
    test_backend_api(base_url)
