#!/usr/bin/env python3
"""
Display Control Script for Motion Detection System
Controls the real-time display via HTTP API endpoints
"""

import requests
import json
import time
import sys

class DisplayController:
    def __init__(self, base_url="http://192.168.1.53:8080"):
        self.base_url = base_url
    
    def get_status(self):
        """Get current system status"""
        try:
            response = requests.get(f"{self.base_url}/status")
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error getting status: {response.status_code}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            return None
    
    def enable_display(self):
        """Enable real-time display"""
        try:
            response = requests.get(f"{self.base_url}/enable_display")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ {result['message']}")
                return True
            else:
                print(f"Error enabling display: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            return False
    
    def disable_display(self):
        """Disable real-time display"""
        try:
            response = requests.get(f"{self.base_url}/disable_display")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ {result['message']}")
                return True
            else:
                print(f"Error disabling display: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            return False
    
    def update_config(self, threshold=None, min_area=None):
        """Update motion detection configuration"""
        config = {}
        if threshold is not None:
            config['threshold'] = threshold
        if min_area is not None:
            config['min_area'] = min_area
        
        if not config:
            print("No configuration parameters provided")
            return False
        
        try:
            response = requests.post(f"{self.base_url}/config", json=config)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ {result['message']}")
                print(f"   Threshold: {result['threshold']}")
                print(f"   Min Area: {result['min_area']}")
                return True
            else:
                print(f"Error updating config: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            return False
    
    def get_temperature(self):
        """Get device temperature"""
        try:
            response = requests.get(f"{self.base_url}/temperature")
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error getting temperature: {response.status_code}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            return None
    
    def monitor_status(self, interval=5):
        """Continuously monitor system status"""
        print(f"Monitoring system status every {interval} seconds...")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                status = self.get_status()
                if status:
                    print(f"\n📊 Status at {time.strftime('%H:%M:%S')}:")
                    print(f"   Display: {'🟢 Enabled' if status['display_enabled'] else '🔴 Disabled'}")
                    print(f"   Motion Detection: {'🟢 Active' if status['motion_detection_active'] else '🔴 Inactive'}")
                    print(f"   Threshold: {status['threshold']}")
                    print(f"   Min Area: {status['min_area']}")
                    if status.get('temperature_celsius') is not None:
                        print(f"   Temperature: {status['temperature_celsius']:.1f}°C ({status['temperature_fahrenheit']:.1f}°F)")
                    else:
                        print(f"   Temperature: ❌ Unable to read")
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Display Control for Motion Detection System')
    parser.add_argument('--url', default='http://localhost:8080', help='API base URL (default: http://localhost:8080)')
    parser.add_argument('--enable', action='store_true', help='Enable real-time display')
    parser.add_argument('--disable', action='store_true', help='Disable real-time display')
    parser.add_argument('--status', action='store_true', help='Show current status')
    parser.add_argument('--monitor', action='store_true', help='Continuously monitor status')
    parser.add_argument('--temperature', action='store_true', help='Get current device temperature')
    parser.add_argument('--threshold', type=int, help='Update motion threshold')
    parser.add_argument('--min-area', type=int, help='Update minimum motion area')
    
    args = parser.parse_args()
    
    controller = DisplayController(args.url)
    
    if args.enable:
        controller.enable_display()
    elif args.disable:
        controller.disable_display()
    elif args.status:
        status = controller.get_status()
        if status:
            print("📊 Current Status:")
            print(f"   Display: {'🟢 Enabled' if status['display_enabled'] else '🔴 Disabled'}")
            print(f"   Motion Detection: {'🟢 Active' if status['motion_detection_active'] else '🔴 Inactive'}")
            print(f"   Threshold: {status['threshold']}")
            print(f"   Min Area: {status['min_area']}")
    elif args.monitor:
        controller.monitor_status()
    elif args.temperature:
        temp_data = controller.get_temperature()
        if temp_data:
            if temp_data.get('status') == 'success':
                print(f"🌡️  Device Temperature:")
                print(f"   Celsius: {temp_data['temperature_celsius']:.1f}°C")
                print(f"   Fahrenheit: {temp_data['temperature_fahrenheit']:.1f}°F")
                print(f"   Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(temp_data['timestamp']))}")
            else:
                print(f"❌ Error reading temperature: {temp_data.get('message', 'Unknown error')}")
        else:
            print("❌ Failed to get temperature data")
    elif args.threshold is not None or args.min_area is not None:
        controller.update_config(args.threshold, args.min_area)
    else:
        print("No action specified. Use --help for usage information.")
        print("\nQuick Examples:")
        print("  python control_display.py --enable     # Enable display")
        print("  python control_display.py --disable    # Disable display")
        print("  python control_display.py --status     # Show status")
        print("  python control_display.py --monitor    # Monitor continuously")
        print("  python control_display.py --temperature  # Get device temperature")
        print("  python control_display.py --threshold 20 --min-area 300  # Update config")

if __name__ == "__main__":
    main()
