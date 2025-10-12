#!/usr/bin/env python3
"""
Motion Detection System for Raspberry Pi Camera using PiCamera2
More reliable than OpenCV on Raspberry Pi
"""

import cv2
import numpy as np
import os
import time
from datetime import datetime
import logging
from pathlib import Path
from picamera2 import Picamera2
from picamera2.encoders import JpegEncoder
from picamera2.outputs import FileOutput
import threading
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import subprocess

class PiCameraMotionDetector:
    def __init__(self, threshold=25, min_area=500, 
                 output_dir="motion_images", log_file="motion_detector.log",
                 enable_display=False, api_port=8080):
        """
        Initialize the PiCamera2 motion detector
        
        Args:
            threshold: Motion detection threshold (lower = more sensitive)
            min_area: Minimum area of motion to trigger detection
            output_dir: Directory to store motion images
            log_file: Log file path
            enable_display: Whether to show real-time display (default: False)
            api_port: Port for the control API (default: 8080)
        """
        self.threshold = threshold
        self.min_area = min_area
        self.output_dir = Path(output_dir)
        self.log_file = log_file
        self.enable_display = enable_display
        self.api_port = api_port
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Initialize camera
        self.camera = None
        self.prev_frame = None
        
        # Motion detection parameters
        self.motion_frames = 0
        self.consecutive_motion_threshold = 3
        
        # Display control
        self.display_enabled = enable_display
        self.display_lock = threading.Lock()
        
        # Start API server in background
        self.api_server = None
        self.start_api_server()
        
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def get_device_temperature(self):
        """Get device temperature from thermal zone on Raspberry Pi"""
        try:
            # Try multiple thermal zone paths for Raspberry Pi
            thermal_paths = [
                '/sys/class/thermal/thermal_zone0/temp',
                '/sys/class/thermal/thermal_zone1/temp',
                '/sys/devices/virtual/thermal/thermal_zone0/temp'
            ]
            
            for thermal_path in thermal_paths:
                try:
                    result = subprocess.run(
                        ['cat', thermal_path],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    
                    if result.returncode == 0 and result.stdout.strip():
                        # Convert millidegrees to degrees Celsius
                        temp_millidegrees = int(result.stdout.strip())
                        temp_celsius = temp_millidegrees / 1000.0
                        self.logger.info(f"Temperature read successfully from {thermal_path}: {temp_celsius:.1f}°C")
                        return temp_celsius
                except Exception as e:
                    self.logger.debug(f"Failed to read from {thermal_path}: {e}")
                    continue
            
            # If all thermal paths fail, try vcgencmd
            try:
                result = subprocess.run(
                    ['vcgencmd', 'measure_temp'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode == 0:
                    # Parse output like "temp=45.1'C"
                    temp_str = result.stdout.strip()
                    if "temp=" in temp_str and "'C" in temp_str:
                        temp_celsius = float(temp_str.split("temp=")[1].split("'C")[0])
                        self.logger.info(f"Temperature read successfully via vcgencmd: {temp_celsius:.1f}°C")
                        return temp_celsius
            except Exception as e:
                self.logger.debug(f"Failed to read temperature via vcgencmd: {e}")
            
            self.logger.warning("All temperature reading methods failed")
            return None
                
        except Exception as e:
            self.logger.error(f"Error reading temperature: {e}")
            return None
    
    def start_api_server(self):
        """Start the HTTP API server for display control"""
        try:
            # Store reference to self (the detector instance)
            detector_instance = self
            
            class DisplayControlHandler(BaseHTTPRequestHandler):
                def end_headers(self):
                    # Add CORS headers to all responses
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
                    self.send_header('Access-Control-Allow-Headers', 'Content-Type')
                    super().end_headers()

                def do_OPTIONS(self):
                    # Handle preflight CORS requests
                    self.send_response(200)
                    self.end_headers()

                def do_GET(self):
                    """Handle GET requests for status and control"""
                    parsed_path = urllib.parse.urlparse(self.path)
                    path = parsed_path.path
                    
                    if path == '/status':
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        
                        with detector_instance.display_lock:
                            temperature = detector_instance.get_device_temperature()
                            status = {
                                'display_enabled': detector_instance.display_enabled,
                                'motion_detection_active': detector_instance.camera is not None,
                                'threshold': detector_instance.threshold,
                                'min_area': detector_instance.min_area,
                                'temperature_celsius': temperature,
                                'temperature_fahrenheit': temperature * 9/5 + 32 if temperature is not None else None
                            }
                        
                        self.wfile.write(json.dumps(status).encode())
                        
                    elif path == '/enable_display':
                        with detector_instance.display_lock:
                            detector_instance.display_enabled = True
                        
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        response = {'status': 'success', 'message': 'Display enabled', 'display_enabled': True}
                        self.wfile.write(json.dumps(response).encode())
                        
                    elif path == '/disable_display':
                        with detector_instance.display_lock:
                            detector_instance.display_enabled = False
                        
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        response = {'status': 'success', 'message': 'Display disabled', 'display_enabled': False}
                        self.wfile.write(json.dumps(response).encode())
                        
                    elif path == '/temperature':
                        temperature = detector_instance.get_device_temperature()
                        
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        
                        if temperature is not None:
                            response = {
                                'status': 'success',
                                'temperature_celsius': temperature,
                                'temperature_fahrenheit': temperature * 9/5 + 32,
                                'timestamp': time.time()
                            }
                        else:
                            response = {
                                'status': 'error',
                                'message': 'Failed to read temperature',
                                'timestamp': time.time()
                            }
                        
                        self.wfile.write(json.dumps(response).encode())
                        
                    else:
                        self.send_response(404)
                        self.end_headers()
                        self.wfile.write(b'Not Found')
                
                def do_POST(self):
                    """Handle POST requests for configuration changes"""
                    if self.path == '/config':
                        content_length = int(self.headers['Content-Length'])
                        post_data = self.rfile.read(content_length)
                        
                        try:
                            config = json.loads(post_data.decode('utf-8'))
                            
                            if 'threshold' in config:
                                detector_instance.threshold = int(config['threshold'])
                            if 'min_area' in config:
                                detector_instance.min_area = int(config['min_area'])
                            
                            self.send_response(200)
                            self.send_header('Content-type', 'application/json')
                            self.end_headers()
                            response = {
                                'status': 'success',
                                'message': 'Configuration updated',
                                'threshold': detector_instance.threshold,
                                'min_area': detector_instance.min_area
                            }
                            self.wfile.write(json.dumps(response).encode())
                            
                        except Exception as e:
                            self.send_response(400)
                            self.send_header('Content-type', 'application/json')
                            self.end_headers()
                            response = {'status': 'error', 'message': str(e)}
                            self.wfile.write(json.dumps(response).encode())
                    else:
                        self.send_response(404)
                        self.end_headers()
                        self.wfile.write(b'Not Found')
                
                def log_message(self, format, *args):
                    """Suppress HTTP server logging"""
                    pass
            
            # Start server in background thread
            def run_server():
                try:
                    # Bind to all network interfaces (0.0.0.0) instead of just localhost
                    self.api_server = HTTPServer(('0.0.0.0', self.api_port), DisplayControlHandler)
                    self.logger.info(f"API server started on port {self.api_port} (accessible from network)")
                    self.api_server.serve_forever()
                except Exception as e:
                    self.logger.error(f"Failed to start API server: {e}")
            
            api_thread = threading.Thread(target=run_server, daemon=True)
            api_thread.start()
            
        except Exception as e:
            self.logger.error(f"Failed to start API server: {e}")
        
    def start_camera(self):
        """Initialize and start the PiCamera2"""
        try:
            self.camera = Picamera2()
            
            # Configure camera for motion detection
            config = self.camera.create_preview_configuration(
                main={"size": (640, 480), "format": "RGB888"},
                controls={"FrameDurationLimits": (33333, 33333)}  # 30 FPS
            )
            
            self.camera.configure(config)
            self.camera.start()
            
            # Wait for camera to start
            time.sleep(1)
            
            self.logger.info("PiCamera2 started successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start PiCamera2: {e}")
            return False
    
    def stop_camera(self):
        """Stop and release the camera"""
        if self.camera:
            self.camera.stop()
            self.logger.info("Camera stopped")
        
        # Stop API server
        if self.api_server:
            self.api_server.shutdown()
            self.logger.info("API server stopped")
    
    def capture_frame(self):
        """Capture a frame from PiCamera2"""
        try:
            frame = self.camera.capture_array()
            # Convert from RGB to BGR for OpenCV compatibility
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            return frame_bgr
        except Exception as e:
            self.logger.error(f"Failed to capture frame: {e}")
            return None
    
    def preprocess_frame(self, frame):
        """Preprocess frame for motion detection"""
        if frame is None:
            return None
            
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (21, 21), 0)
        
        return blurred
    
    def detect_motion(self, current_frame):
        """Detect motion between current and previous frame"""
        if self.prev_frame is None:
            self.prev_frame = current_frame
            return False, 0
        
        # Calculate absolute difference between frames
        frame_delta = cv2.absdiff(self.prev_frame, current_frame)
        
        # Apply threshold to get binary image
        thresh = cv2.threshold(frame_delta, self.threshold, 255, cv2.THRESH_BINARY)[1]
        
        # Dilate to fill in holes
        thresh = cv2.dilate(thresh, None, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Check for significant motion
        motion_detected = False
        max_area = 0
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > self.min_area:
                motion_detected = True
                max_area = max(max_area, area)
        
        # Update previous frame
        self.prev_frame = current_frame
        
        return motion_detected, max_area
    
    def save_motion_image(self, frame, motion_area):
        """Save image with motion detection timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        filename = f"motion_{timestamp}_area_{motion_area}.jpg"
        filepath = self.output_dir / filename
        
        try:
            cv2.imwrite(str(filepath), frame)
            self.logger.info(f"Motion image saved: {filename} (area: {motion_area})")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save image {filename}: {e}")
            return False
    
    def run_detection(self, duration=None, max_images=None):
        """
        Run motion detection loop
        
        Args:
            duration: Duration to run in seconds (None for infinite)
            max_images: Maximum number of images to capture (None for unlimited)
        """
        if not self.start_camera():
            return
        
        self.logger.info("Starting PiCamera2 motion detection...")
        self.logger.info(f"Output directory: {self.output_dir.absolute()}")
        self.logger.info(f"Threshold: {self.threshold}, Min area: {self.min_area}")
        self.logger.info(f"Display enabled: {self.display_enabled}")
        self.logger.info(f"API server running on port {self.api_port}")
        
        start_time = time.time()
        images_captured = 0
        
        try:
            while True:
                # Check duration limit
                if duration and (time.time() - start_time) > duration:
                    self.logger.info(f"Duration limit reached ({duration}s)")
                    break
                
                # Check image limit
                if max_images and images_captured >= max_images:
                    self.logger.info(f"Image limit reached ({max_images} images)")
                    break
                
                # Capture frame
                frame = self.capture_frame()
                if frame is None:
                    self.logger.warning("Failed to capture frame")
                    time.sleep(0.1)
                    continue
                
                # Preprocess frame
                processed_frame = self.preprocess_frame(frame)
                if processed_frame is None:
                    continue
                
                # Detect motion
                motion_detected, motion_area = self.detect_motion(processed_frame)
                
                if motion_detected:
                    self.motion_frames += 1
                    
                    # Only save if we have consecutive motion frames (reduces false positives)
                    if self.motion_frames >= self.consecutive_motion_threshold:
                        if self.save_motion_image(frame, motion_area):
                            images_captured += 1
                        self.motion_frames = 0  # Reset counter
                else:
                    self.motion_frames = 0
                
                # Display frame based on current setting
                with self.display_lock:
                    should_display = self.display_enabled
                
                if should_display:
                    cv2.imshow('PiCamera2 Motion Detection', frame)
                    
                    # Check for key press to exit
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        self.logger.info("Quit signal received")
                        break
                else:
                    # Small delay when display is disabled
                    time.sleep(0.05)
                
                # Small delay to reduce CPU usage
                time.sleep(0.05)
                
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Error during detection: {e}")
        finally:
            cv2.destroyAllWindows()
            self.stop_camera()
            self.logger.info(f"Motion detection stopped. Captured {images_captured} images.")

def main():
    """Main function to run the PiCamera2 motion detector"""
    import argparse
    
    parser = argparse.ArgumentParser(description='PiCamera2 Motion Detection System')
    parser.add_argument('--threshold', type=int, default=25, help='Motion threshold (default: 25)')
    parser.add_argument('--min-area', type=int, default=500, help='Minimum motion area (default: 500)')
    parser.add_argument('--output-dir', default='motion_images', help='Output directory (default: motion_images)')
    parser.add_argument('--duration', type=int, help='Run duration in seconds (default: infinite)')
    parser.add_argument('--max-images', type=int, help='Maximum images to capture (default: unlimited)')
    parser.add_argument('--log-file', default='motion_detector.log', help='Log file path (default: motion_detector.log)')
    parser.add_argument('--enable-display', action='store_true', help='Enable real-time display (disabled by default)')
    parser.add_argument('--api-port', type=int, default=8080, help='API server port (default: 8080)')
    
    args = parser.parse_args()
    
    # Create motion detector
    detector = PiCameraMotionDetector(
        threshold=args.threshold,
        min_area=args.min_area,
        output_dir=args.output_dir,
        log_file=args.log_file,
        enable_display=args.enable_display,
        api_port=args.api_port
    )
    
    # Run detection
    detector.run_detection(duration=args.duration, max_images=args.max_images)

if __name__ == "__main__":
    main()
