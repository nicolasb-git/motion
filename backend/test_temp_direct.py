#!/usr/bin/env python3
"""
Test temperature reading directly on Raspberry Pi
"""

import subprocess
import os

def test_temperature_direct():
    """Test temperature reading methods directly"""
    
    print("Testing Temperature Reading Methods")
    print("=" * 40)
    
    # Test 1: Thermal zone files
    print("\n1. Testing thermal zone files:")
    thermal_paths = [
        '/sys/class/thermal/thermal_zone0/temp',
        '/sys/class/thermal/thermal_zone1/temp',
        '/sys/devices/virtual/thermal/thermal_zone0/temp'
    ]
    
    for path in thermal_paths:
        print(f"   Testing: {path}")
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    content = f.read().strip()
                    if content:
                        temp_millidegrees = int(content)
                        temp_celsius = temp_millidegrees / 1000.0
                        print(f"   SUCCESS: {temp_celsius:.1f}C")
                        return temp_celsius
                    else:
                        print("   ERROR: File is empty")
            except Exception as e:
                print(f"   ERROR: {e}")
        else:
            print("   ERROR: File does not exist")
    
    # Test 2: vcgencmd
    print("\n2. Testing vcgencmd:")
    try:
        result = subprocess.run(
            ['vcgencmd', 'measure_temp'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            print(f"   SUCCESS: {result.stdout.strip()}")
            temp_str = result.stdout.strip()
            if "temp=" in temp_str and "'C" in temp_str:
                temp_celsius = float(temp_str.split("temp=")[1].split("'C")[0])
                print(f"   PARSED: {temp_celsius:.1f}C")
                return temp_celsius
        else:
            print(f"   ERROR: {result.stderr}")
    except Exception as e:
        print(f"   ERROR: {e}")
    
    print("\nAll temperature reading methods failed!")
    return None

if __name__ == "__main__":
    temp = test_temperature_direct()
    if temp:
        print(f"\nFinal temperature: {temp:.1f}C")
    else:
        print("\nCould not read temperature")
