#!/usr/bin/env python3
"""
Advanced Camera Test Script for Raspberry Pi
Tests multiple camera backends and provides detailed diagnostics
"""

import cv2
import time
import sys
import subprocess
import os

def run_system_command(cmd):
    """Run system command and return output"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except Exception as e:
        return "", str(e), -1

def check_system_status():
    """Check system camera status"""
    print("=== System Camera Status ===")
    
    # Check video devices
    stdout, stderr, code = run_system_command("ls -la /dev/video*")
    if code == 0:
        print("Video devices found:")
        print(stdout)
    else:
        print("No video devices found")
    
    # Check camera interface
    stdout, stderr, code = run_system_command("vcgencmd get_camera")
    if code == 0:
        print(f"Camera interface: {stdout}")
    else:
        print("Could not check camera interface")
    
    # Check user groups
    stdout, stderr, code = run_system_command("groups $USER")
    if code == 0:
        print(f"User groups: {stdout}")
        if "video" in stdout:
            print("✅ User is in video group")
        else:
            print("❌ User is NOT in video group")
    
    # Check camera permissions
    stdout, stderr, code = run_system_command("ls -la /dev/video0 2>/dev/null")
    if code == 0:
        print(f"Camera permissions: {stdout}")
    else:
        print("❌ Camera device not accessible")
    
    print()

def test_camera_backend(backend_name, backend_id, camera_index=0):
    """Test specific camera backend"""
    print(f"Testing {backend_name} (ID: {backend_id})...")
    
    try:
        camera = cv2.VideoCapture(camera_index, backend_id)
        
        if not camera.isOpened():
            print(f"  ❌ Failed to open camera with {backend_name}")
            return False, None
        
        # Try to read a frame
        ret, frame = camera.read()
        if not ret:
            print(f"  ❌ Failed to capture frame with {backend_name}")
            camera.release()
            return False, None
        
        # Get camera properties
        width = int(camera.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = camera.get(cv2.CAP_PROP_FPS)
        
        print(f"  ✅ Success! Resolution: {width}x{height}, FPS: {fps}")
        
        camera.release()
        return True, frame
        
    except Exception as e:
        print(f"  ❌ Error with {backend_name}: {e}")
        return False, None

def test_picamera2():
    """Test PiCamera2 (newer Raspberry Pi camera library)"""
    print("Testing PiCamera2...")
    
    try:
        # Try to import picamera2
        import picamera2
        from picamera2 import Picamera2
        
        # Initialize camera
        picam2 = Picamera2()
        config = picam2.create_preview_configuration()
        picam2.configure(config)
        picam2.start()
        
        # Capture frame
        frame = picam2.capture_array()
        picam2.stop()
        
        print(f"  ✅ PiCamera2 Success! Resolution: {frame.shape[1]}x{frame.shape[0]}")
        return True, frame
        
    except ImportError:
        print("  ❌ PiCamera2 not installed")
        return False, None
    except Exception as e:
        print(f"  ❌ PiCamera2 error: {e}")
        return False, None

def test_system_camera():
    """Test system camera tools"""
    print("=== Testing System Camera Tools ===")
    
    # Test raspistill
    stdout, stderr, code = run_system_command("raspistill -o /tmp/test.jpg -t 1000")
    if code == 0:
        print("✅ raspistill works")
        if os.path.exists("/tmp/test.jpg"):
            print("✅ Test image captured")
            os.remove("/tmp/test.jpg")
        else:
            print("❌ Test image not found")
    else:
        print(f"❌ raspistill failed: {stderr}")
    
    # Test libcamera-still (newer Pi OS)
    stdout, stderr, code = run_system_command("libcamera-still -o /tmp/test2.jpg -t 1000")
    if code == 0:
        print("✅ libcamera-still works")
        if os.path.exists("/tmp/test2.jpg"):
            print("✅ Test image captured")
            os.remove("/tmp/test2.jpg")
        else:
            print("❌ Test image not found")
    else:
        print(f"❌ libcamera-still failed: {stderr}")
    
    print()

def main():
    """Main test function"""
    print("Advanced Raspberry Pi Camera Test")
    print("=" * 40)
    
    # Check system status
    check_system_status()
    
    # Test system camera tools
    test_system_camera()
    
    print("=== Testing OpenCV Camera Backends ===")
    
    # Test different OpenCV backends
    backends = [
        ("V4L2", cv2.CAP_V4L2),
        ("V4L", cv2.CAP_V4L),
        ("GStreamer", cv2.CAP_GSTREAMER),
        ("FFMPEG", cv2.CAP_FFMPEG),
        ("Any", cv2.CAP_ANY)
    ]
    
    working_backend = None
    working_frame = None
    
    for backend_name, backend_id in backends:
        success, frame = test_camera_backend(backend_name, backend_id)
        if success:
            working_backend = backend_name
            working_frame = frame
            break
    
    print()
    
    # Test PiCamera2
    print("=== Testing PiCamera2 ===")
    picamera2_success, picamera2_frame = test_picamera2()
    
    print()
    print("=== Summary ===")
    
    if working_backend:
        print(f"✅ OpenCV {working_backend} backend works")
    else:
        print("❌ No OpenCV backends work")
    
    if picamera2_success:
        print("✅ PiCamera2 works")
    else:
        print("❌ PiCamera2 doesn't work")
    
    if working_backend or picamera2_success:
        print("\n🎉 Camera is working! You can proceed with motion detection.")
        return True
    else:
        print("\n💥 Camera is not working. Please check hardware and configuration.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
