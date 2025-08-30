#!/usr/bin/env python3
"""
Simple CORS Proxy for Motion Detection Frontend
Bypasses CORS issues by proxying requests to the Raspberry Pi API
"""

import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
import sys

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Default API URL
DEFAULT_API_URL = "http://192.168.1.53:8080"

@app.route('/proxy/<path:endpoint>', methods=['GET', 'POST'])
def proxy_request(endpoint):
    """Proxy requests to the Raspberry Pi API"""
    try:
        # Get the target API URL from query parameter or use default
        api_url = request.args.get('api_url', DEFAULT_API_URL)
        target_url = f"{api_url}/{endpoint}"
        
        # Forward the request
        if request.method == 'GET':
            response = requests.get(target_url)
        elif request.method == 'POST':
            response = requests.post(target_url, json=request.get_json())
        else:
            return jsonify({'error': 'Method not allowed'}), 405
        
        # Return the response
        return jsonify(response.json()), response.status_code
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Proxy error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'CORS proxy is running'})

if __name__ == '__main__':
    port = 5000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"Invalid port number: {sys.argv[1]}")
            print("Using default port 5000")
    
    # Check if port is available
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(('localhost', port))
        sock.close()
    except OSError:
        print(f"⚠️  Port {port} is already in use!")
        print(f"🔧 Trying port {port + 1}...")
        port += 1
        try:
            sock.bind(('localhost', port))
            sock.close()
        except OSError:
            print(f"❌ Port {port} also in use. Please specify a different port.")
            print(f"💡 Usage: python proxy.py [PORT]")
            sys.exit(1)
    
    print(f"🚀 CORS Proxy started on port {port}")
    print(f"🔗 Proxy requests to: {DEFAULT_API_URL}")
    print(f"📱 Use this URL in your frontend: http://localhost:{port}/proxy/")
    print(f"⏹️  Press Ctrl+C to stop")
    print("-" * 50)
    
    try:
        app.run(host='0.0.0.0', port=port, debug=False)
    except OSError as e:
        print(f"❌ Failed to start server: {e}")
        print(f"💡 Try a different port: python proxy.py [PORT]")
