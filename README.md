# 🎥 Raspberry Pi Motion Detection System

A sophisticated motion detection system for Raspberry Pi cameras that captures and stores images only when motion is detected. Built with PiCamera2 for optimal performance on Raspberry Pi hardware.

## ✨ Features

- **🎯 Smart Motion Detection**: Advanced frame differencing with configurable thresholds
- **📸 Selective Capture**: Only saves images when motion is detected
- **🔄 Real-time Display Control**: Toggle camera display on/off via HTTP API
- **⚙️ Dynamic Configuration**: Update detection parameters in real-time
- **📊 Status Monitoring**: Real-time system status and monitoring
- **🌡️ Temperature Monitoring**: Live Raspberry Pi temperature display with color-coded alerts
- **🔒 False Positive Reduction**: Consecutive motion frame validation
- **📁 Organized Storage**: Timestamped images with motion area information
- **🌐 HTTP API**: RESTful endpoints for remote control and monitoring
- **💻 Modern Web Interface**: Responsive frontend with real-time temperature widget

## 🚀 Quick Start

### Prerequisites

- Raspberry Pi (3 or 4 recommended)
- Raspberry Pi Camera Module
- Python 3.7+
- Internet connection for package installation

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/nicolasb-git/motion.git
   cd motion/backend
   ```

2. **Install system dependencies**
   ```bash
   sudo apt update
   sudo apt install python3-opencv python3-numpy python3-pip python3-venv
   ```

3. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. **Install Python packages**
   ```bash
   pip install -r requirements.txt
   ```

5. **Enable camera in raspi-config**
   ```bash
   sudo raspi-config
   # Navigate to: Interface Options > Camera > Enable
   ```

## 🎮 Usage

### **Backend: Motion Detection System**

Start the motion detection system:

```bash
# Default settings
python main_picamera2.py

# Custom settings
python main_picamera2.py --threshold 20 --min-area 300

# Disable display from start
python main_picamera2.py --disable-display

# Custom API port
python main_picamera2.py --api-port 9000
```

### **Frontend: Web Control Interface**

#### **Quick Start**
```bash
cd frontend
python server.py
```
Then open `http://localhost:3000` in your browser.

#### **Features**
- **🌐 Remote Control**: Control from any device, anywhere
- **📱 Responsive Design**: Works on desktop, tablet, and mobile
- **🎯 Real-time Updates**: Live status monitoring and control
- **🌡️ Temperature Widget**: Live Raspberry Pi temperature display with color-coded alerts
- **📊 Visual Dashboard**: Beautiful, intuitive interface
- **🔗 Easy Setup**: Simple API URL configuration
- **⏱️ Auto-refresh**: Temperature updates every 2 seconds during monitoring

#### **Deployment Options**
- **Local Network**: Run `python server.py` on any computer
- **Cloud Hosting**: Deploy to GitHub Pages, Netlify, Vercel, etc.
- **Web Server**: Upload to any web hosting service
- **Direct Access**: Open `index.html` in browser (limited features)

### Display Control API

The system includes a built-in HTTP API server for real-time control:

#### **Endpoints**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/status` | GET | Get current system status (includes temperature) |
| `/temperature` | GET | Get device temperature only |
| `/enable_display` | GET | Enable real-time display |
| `/disable_display` | GET | Disable real-time display |
| `/config` | POST | Update motion detection parameters |

#### **API Usage Examples**

**Enable Display**
```bash
curl http://localhost:8080/enable_display
```

**Disable Display**
```bash
curl http://localhost:8080/disable_display
```

**Get Status**
```bash
curl http://localhost:8080/status
```

**Get Temperature**
```bash
curl http://localhost:8080/temperature
```

**Update Configuration**
```bash
curl -X POST http://localhost:8080/config \
  -H "Content-Type: application/json" \
  -d '{"threshold": 20, "min_area": 300}'
```

### Command Line Control

Use the included control script for easy management:

```bash
# Enable display
python control_display.py --enable

# Disable display
python control_display.py --disable

# Check status
python control_display.py --status

# Get temperature
python control_display.py --temperature

# Monitor continuously
python control_display.py --monitor

# Update settings
python control_display.py --threshold 20 --min-area 300

# Custom API URL
python control_display.py --url http://192.168.1.100:8080 --status
```

## ⚙️ Configuration

### Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--threshold` | Motion detection sensitivity (lower = more sensitive) | 25 |
| `--min-area` | Minimum motion area to trigger capture | 500 |
| `--output-dir` | Directory for storing motion images | `motion_images` |
| `--duration` | Run duration in seconds | Infinite |
| `--max-images` | Maximum images to capture | Unlimited |
| `--log-file` | Log file path | `motion_detector.log` |
| `--disable-display` | Start with display disabled | False |
| `--api-port` | HTTP API server port | 8080 |

### Real-time Configuration Updates

The system supports updating parameters without restarting:

```python
# Example: Update threshold and min_area via API
import requests

# Update motion detection parameters
response = requests.post('http://localhost:8080/config', 
                        json={'threshold': 15, 'min_area': 200})
print(response.json())
```

## 📁 Project Structure

```
motion/
├── backend/
│   ├── main_picamera2.py          # Main motion detection system
│   ├── control_display.py         # Display control script
│   ├── requirements.txt           # Python dependencies
│   ├── config.py                  # Configuration file
│   ├── test_camera.py            # Basic camera test
│   ├── test_camera_advanced.py   # Advanced camera diagnostics
│   └── main_picamera2_debug.py   # Debug version with verbose logging
├── frontend/                      # Modern web interface
│   ├── index.html                 # Main HTML interface with temperature widget
│   ├── styles.css                 # Responsive CSS styling with temperature colors
│   ├── script.js                  # JavaScript functionality with temperature monitoring
│   ├── server.py                  # Simple HTTP server
│   ├── server_enhanced.py         # Enhanced HTTP server with CORS
│   └── README.md                  # Frontend documentation
└── README.md                      # This file
```

## 🔧 Troubleshooting

### Camera Issues

1. **Camera not detected**
   ```bash
   # Check camera connection
   ls -la /dev/video*
   
   # Test with system tools
   raspistill -o test.jpg
   ```

2. **Permission errors**
   ```bash
   # Add user to video group
   sudo usermod -a -G video $USER
   
   # Check group membership
   groups $USER
   ```

3. **OpenCV camera failures**
   - Use `test_camera_advanced.py` for diagnostics
   - PiCamera2 is more reliable than OpenCV on Raspberry Pi

### Performance Issues

1. **High CPU usage**
   - Disable display: `python control_display.py --disable`
   - Increase motion threshold
   - Reduce frame rate

2. **Memory issues**
   - Limit captured images: `--max-images 100`
   - Set run duration: `--duration 3600`

### API Connection Issues

1. **Port conflicts**
   ```bash
   # Use custom port
   python main_picamera2.py --api-port 9000
   ```

2. **Firewall blocking**
   ```bash
   # Allow port through firewall
   sudo ufw allow 8080
   ```

## 🌡️ Temperature Monitoring

### Temperature Features

- **Real-time Display**: Live temperature widget in web interface
- **Color-coded Alerts**: 
  - 🟢 **Green**: < 50°C (Normal)
  - 🟡 **Yellow**: 50-70°C (Warning)
  - 🔴 **Red**: > 70°C (Danger)
- **Dual Units**: Celsius and Fahrenheit display
- **Auto-refresh**: Updates every 2 seconds during monitoring
- **Multiple Sources**: Thermal zones and vcgencmd support

### Temperature API

```bash
# Get temperature only
curl http://localhost:8080/temperature

# Get full status (includes temperature)
curl http://localhost:8080/status

# Command line temperature check
python control_display.py --temperature
```

### Temperature Response Format

```json
{
  "status": "success",
  "temperature_celsius": 39.4,
  "temperature_fahrenheit": 102.9,
  "timestamp": 1760262769.507
}
```

## 📊 Monitoring and Logs

### Log Files

- **Motion detection logs**: `motion_detector.log`
- **API server logs**: Included in main log file
- **Temperature logs**: Temperature readings and errors
- **Error tracking**: Automatic error logging and reporting

### Status Monitoring

Monitor system status in real-time:

```bash
# Continuous monitoring
python control_display.py --monitor

# Single status check
python control_display.py --status
```

### Performance Metrics

The system tracks:
- Frames captured per second
- Motion detection accuracy
- Image storage statistics
- API response times

## 🔒 Security Considerations

- **Local API only**: Server runs on localhost by default
- **No authentication**: Intended for local network use
- **Port customization**: Change default port if needed
- **Firewall rules**: Configure network access as needed

## 🚀 Future Enhancements

- [x] Web-based control interface
- [x] Temperature monitoring widget
- [ ] Email/SMS notifications
- [ ] Cloud storage integration
- [ ] Machine learning motion detection
- [ ] Multi-camera support
- [ ] Scheduled recording
- [ ] Video recording mode
- [ ] Temperature history charts
- [ ] Temperature alerts and notifications

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
- Check the troubleshooting section
- Review the logs for error details
- Test with the diagnostic scripts
- Open an issue on GitHub

---

**Happy motion detecting! 🎥✨**
