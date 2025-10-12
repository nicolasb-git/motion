#!/usr/bin/env python3
"""
Raspberry Pi Temperature Test Script
Tests different methods to read temperature on Raspberry Pi 4
"""

import subprocess
import os

def test_thermal_zones():
    """Test reading from thermal zone files"""
    print("🌡️ Testing Thermal Zone Files")
    print("=" * 40)
    
    thermal_paths = [
        '/sys/class/thermal/thermal_zone0/temp',
        '/sys/class/thermal/thermal_zone1/temp',
        '/sys/devices/virtual/thermal/thermal_zone0/temp'
    ]
    
    for path in thermal_paths:
        print(f"\nTesting: {path}")
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    content = f.read().strip()
                    if content:
                        temp_millidegrees = int(content)
                        temp_celsius = temp_millidegrees / 1000.0
                        print(f"✅ Found: {temp_celsius:.1f}°C")
                    else:
                        print("❌ File exists but is empty")
            except Exception as e:
                print(f"❌ Error reading file: {e}")
        else:
            print("❌ File does not exist")

def test_vcgencmd():
    """Test vcgencmd measure_temp command"""
    print("\n🌡️ Testing vcgencmd")
    print("=" * 40)
    
    try:
        result = subprocess.run(
            ['vcgencmd', 'measure_temp'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            print(f"✅ vcgencmd output: {result.stdout.strip()}")
            
            # Parse temperature
            temp_str = result.stdout.strip()
            if "temp=" in temp_str and "'C" in temp_str:
                temp_celsius = float(temp_str.split("temp=")[1].split("'C")[0])
                print(f"✅ Parsed temperature: {temp_celsius:.1f}°C")
            else:
                print("❌ Could not parse temperature from vcgencmd output")
        else:
            print(f"❌ vcgencmd failed: {result.stderr}")
    except FileNotFoundError:
        print("❌ vcgencmd command not found")
    except Exception as e:
        print(f"❌ Error running vcgencmd: {e}")

def test_system_info():
    """Test system information"""
    print("\n📊 System Information")
    print("=" * 40)
    
    # Check if we're on Raspberry Pi
    try:
        with open('/proc/cpuinfo', 'r') as f:
            cpuinfo = f.read()
            if 'Raspberry Pi' in cpuinfo:
                print("✅ Running on Raspberry Pi")
                # Extract model info
                for line in cpuinfo.split('\n'):
                    if 'Model' in line:
                        print(f"   {line}")
            else:
                print("❌ Not running on Raspberry Pi")
    except Exception as e:
        print(f"❌ Error reading cpuinfo: {e}")
    
    # Check thermal zones
    try:
        thermal_dir = '/sys/class/thermal'
        if os.path.exists(thermal_dir):
            zones = [d for d in os.listdir(thermal_dir) if d.startswith('thermal_zone')]
            print(f"✅ Found thermal zones: {zones}")
        else:
            print("❌ Thermal directory not found")
    except Exception as e:
        print(f"❌ Error checking thermal zones: {e}")

def main():
    """Main test function"""
    print("Raspberry Pi Temperature Test")
    print("=" * 50)
    
    test_system_info()
    test_thermal_zones()
    test_vcgencmd()
    
    print("\n" + "=" * 50)
    print("Test completed!")

if __name__ == "__main__":
    main()
