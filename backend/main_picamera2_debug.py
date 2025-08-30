#!/usr/bin/env python3
"""
Debug Version of PiCamera2 Motion Detection System
Provides detailed output for troubleshooting
"""

import cv2
import numpy as np
import os
import time
from datetime import datetime
import logging
from pathlib import Path
from picamera2 import Picamera2

class PiCameraMotionDetectorDebug:
    def __init__(self, threshold=25, min_area=500, 
                 output_dir="motion_images", log_file="motion_detector_debug.log"):
        """
        Initialize the debug motion detector
        """
        self.threshold = threshold
        self.min_area = min_area
        self.output_dir = Path(output_dir)
        self.log_file = log_file
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(exist_ok=True)
        print(f"✅ Output directory created/verified: {self.output_dir.absolute()}")
        
        # Setup logging
        self._setup_logging()
        
        # Initialize camera
        self.camera = None
        self.prev_frame = None
        
        # Motion detection parameters
        self.motion_frames = 0
        self.consecutive_motion_threshold = 3
        
        # Debug counters
        self.total_frames = 0
        self.motion_events = 0
        
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.DEBUG,  # Changed to DEBUG level
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def start_camera(self):
        """Initialize and start the PiCamera2"""
        try:
            print("🔧 Initializing PiCamera2...")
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
            
            print("✅ PiCamera2 started successfully")
            self.logger.info("PiCamera2 started successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start PiCamera2: {e}")
            self.logger.error(f"Failed to start PiCamera2: {e}")
            return False
    
    def stop_camera(self):
        """Stop and release the camera"""
        if self.camera:
            self.camera.stop()
            print("🛑 Camera stopped")
            self.logger.info("Camera stopped")
    
    def capture_frame(self):
        """Capture a frame from PiCamera2"""
        try:
            frame = self.camera.capture_array()
            # Convert from RGB to BGR for OpenCV compatibility
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            return frame_bgr
        except Exception as e:
            print(f"❌ Failed to capture frame: {e}")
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
        
        print(f"💾 Attempting to save image: {filename}")
        print(f"📁 Full path: {filepath}")
        print(f"📊 Frame shape: {frame.shape}")
        print(f"📊 Frame dtype: {frame.dtype}")
        print(f"📊 Frame min/max values: {frame.min()}/{frame.max()}")
        
        try:
            # Test if we can write to the directory
            test_file = self.output_dir / "test_write.txt"
            with open(test_file, 'w') as f:
                f.write("test")
            os.remove(test_file)
            print("✅ Directory is writable")
            
            # Try to save the image
            success = cv2.imwrite(str(filepath), frame)
            print(f"📸 OpenCV imwrite result: {success}")
            
            if success:
                # Verify file was created
                if filepath.exists():
                    file_size = filepath.stat().st_size
                    print(f"✅ Image saved successfully!")
                    print(f"📁 File size: {file_size} bytes")
                    print(f"📁 File path: {filepath}")
                    self.logger.info(f"Motion image saved: {filename} (area: {motion_area}, size: {file_size} bytes)")
                    return True
                else:
                    print(f"❌ File was not created despite successful imwrite")
                    return False
            else:
                print(f"❌ OpenCV imwrite failed")
                return False
                
        except Exception as e:
            print(f"❌ Error saving image: {e}")
            self.logger.error(f"Failed to save image {filename}: {e}")
            return False
    
    def run_detection(self, duration=None, max_images=None):
        """
        Run motion detection loop with debug output
        """
        if not self.start_camera():
            return
        
        print("🚀 Starting PiCamera2 motion detection...")
        print(f"📁 Output directory: {self.output_dir.absolute()}")
        print(f"⚙️ Threshold: {self.threshold}, Min area: {self.min_area}")
        print(f"🔄 Consecutive motion frames required: {self.consecutive_motion_threshold}")
        
        self.logger.info("Starting PiCamera2 motion detection...")
        self.logger.info(f"Output directory: {self.output_dir.absolute()}")
        self.logger.info(f"Threshold: {self.threshold}, Min area: {self.min_area}")
        
        start_time = time.time()
        images_captured = 0
        
        try:
            while True:
                # Check duration limit
                if duration and (time.time() - start_time) > duration:
                    print(f"⏰ Duration limit reached ({duration}s)")
                    self.logger.info(f"Duration limit reached ({duration}s)")
                    break
                
                # Check image limit
                if max_images and images_captured >= max_images:
                    print(f"🖼️ Image limit reached ({max_images} images)")
                    self.logger.info(f"Image limit reached ({max_images} images)")
                    break
                
                # Capture frame
                frame = self.capture_frame()
                if frame is None:
                    print("⚠️ Failed to capture frame")
                    self.logger.warning("Failed to capture frame")
                    time.sleep(0.1)
                    continue
                
                self.total_frames += 1
                
                # Preprocess frame
                processed_frame = self.preprocess_frame(frame)
                if processed_frame is None:
                    continue
                
                # Detect motion
                motion_detected, motion_area = self.detect_motion(processed_frame)
                
                if motion_detected:
                    self.motion_events += 1
                    self.motion_frames += 1
                    
                    print(f"🎯 MOTION DETECTED! Area: {motion_area}, Consecutive: {self.motion_frames}")
                    
                    # Only save if we have consecutive motion frames (reduces false positives)
                    if self.motion_frames >= self.consecutive_motion_threshold:
                        print(f"💾 Saving image (consecutive motion threshold reached)")
                        if self.save_motion_image(frame, motion_area):
                            images_captured += 1
                            print(f"✅ Image {images_captured} captured successfully!")
                        else:
                            print(f"❌ Failed to save image")
                        self.motion_frames = 0  # Reset counter
                else:
                    if self.motion_frames > 0:
                        print(f"🔄 Motion stopped, resetting counter (was: {self.motion_frames})")
                    self.motion_frames = 0
                
                # Display frame (optional, for debugging)
                cv2.imshow('PiCamera2 Motion Detection (Debug)', frame)
                
                # Check for key press to exit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("👋 Quit signal received")
                    self.logger.info("Quit signal received")
                    break
                
                # Small delay to reduce CPU usage
                time.sleep(0.05)
                
        except KeyboardInterrupt:
            print("⏹️ Interrupted by user")
            self.logger.info("Interrupted by user")
        except Exception as e:
            print(f"💥 Error during detection: {e}")
            self.logger.error(f"Error during detection: {e}")
        finally:
            cv2.destroyAllWindows()
            self.stop_camera()
            
            print(f"\n📊 Detection Summary:")
            print(f"   Total frames processed: {self.total_frames}")
            print(f"   Motion events detected: {self.motion_events}")
            print(f"   Images captured: {images_captured}")
            print(f"   Runtime: {time.time() - start_time:.2f} seconds")
            
            self.logger.info(f"Motion detection stopped. Captured {images_captured} images.")
            self.logger.info(f"Total frames: {self.total_frames}, Motion events: {self.motion_events}")

def main():
    """Main function to run the debug motion detector"""
    import argparse
    
    parser = argparse.ArgumentParser(description='PiCamera2 Motion Detection System (Debug)')
    parser.add_argument('--threshold', type=int, default=25, help='Motion threshold (default: 25)')
    parser.add_argument('--min-area', type=int, default=500, help='Minimum motion area (default: 500)')
    parser.add_argument('--output-dir', default='motion_images', help='Output directory (default: motion_images)')
    parser.add_argument('--duration', type=int, help='Run duration in seconds (default: infinite)')
    parser.add_argument('--max-images', type=int, help='Maximum images to capture (default: unlimited)')
    parser.add_argument('--log-file', default='motion_detector_debug.log', help='Log file path (default: motion_detector_debug.log)')
    
    args = parser.parse_args()
    
    # Create motion detector
    detector = PiCameraMotionDetectorDebug(
        threshold=args.threshold,
        min_area=args.min_area,
        output_dir=args.output_dir,
        log_file=args.log_file
    )
    
    # Run detection
    detector.run_detection(duration=args.duration, max_images=args.max_images)

if __name__ == "__main__":
    main()
