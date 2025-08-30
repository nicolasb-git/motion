#!/usr/bin/env python3
"""
Configuration file for Motion Detection System
Modify these values to customize the behavior
"""

# Camera Settings
CAMERA_INDEX = 0  # Camera device index (usually 0 for Pi Camera)
FRAME_WIDTH = 640  # Frame width in pixels
FRAME_HEIGHT = 480  # Frame height in pixels
FPS = 10  # Frames per second

# Motion Detection Settings
MOTION_THRESHOLD = 25  # Motion detection threshold (0-255, lower = more sensitive)
MIN_MOTION_AREA = 500  # Minimum area of motion to trigger detection (in pixels)
CONSECUTIVE_MOTION_FRAMES = 3  # Number of consecutive motion frames required to save image

# Output Settings
OUTPUT_DIRECTORY = "motion_images"  # Directory to store motion images
LOG_FILE = "motion_detector.log"  # Log file path
IMAGE_FORMAT = "jpg"  # Image format (jpg, png, etc.)

# Performance Settings
FRAME_DELAY = 0.05  # Delay between frames in seconds (reduces CPU usage)
GAUSSIAN_BLUR_SIZE = 21  # Size of Gaussian blur kernel (must be odd)
DILATION_ITERATIONS = 2  # Number of dilation iterations for noise reduction

# Advanced Settings
ENABLE_PREVIEW = True  # Show live preview window
SAVE_MOTION_AREA = True  # Include motion area in filename
SAVE_TIMESTAMP = True  # Include timestamp in filename
MAX_IMAGES = None  # Maximum number of images to capture (None for unlimited)
MAX_DURATION = None  # Maximum runtime in seconds (None for unlimited)

# File Naming
FILENAME_PREFIX = "motion"  # Prefix for saved image files
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S_%f"  # Timestamp format for filenames

# Logging
LOG_LEVEL = "INFO"  # Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"  # Log message format

# Camera Backend Priority (try these in order)
CAMERA_BACKENDS = [
    "cv2.CAP_V4L2",  # Video4Linux2 (Linux)
    "cv2.CAP_ANY",   # Any available backend
]

# Motion Detection Algorithm
USE_FRAME_DIFFERENCING = True  # Use frame differencing for motion detection
USE_BACKGROUND_SUBTRACTION = False  # Use background subtraction (more advanced)
BACKGROUND_LEARNING_RATE = 0.01  # Learning rate for background model

# Image Processing
ENABLE_NOISE_REDUCTION = True  # Apply noise reduction filters
ENABLE_EDGE_DETECTION = False  # Apply edge detection (may improve accuracy)
ENABLE_COLOR_FILTERING = False  # Apply color-based filtering

# Storage Management
AUTO_CLEANUP = False  # Automatically delete old images
MAX_STORAGE_AGE_DAYS = 30  # Maximum age of images to keep (if auto-cleanup enabled)
MAX_STORAGE_SIZE_MB = 1000  # Maximum storage size in MB (if auto-cleanup enabled)

# Notification Settings (for future enhancement)
ENABLE_NOTIFICATIONS = False  # Enable notifications (email, push, etc.)
NOTIFICATION_COOLDOWN = 300  # Seconds between notifications to prevent spam

# Debug Settings
DEBUG_MODE = False  # Enable debug mode for development
SAVE_DEBUG_FRAMES = False  # Save intermediate processing frames
VERBOSE_OUTPUT = False  # Enable verbose console output
