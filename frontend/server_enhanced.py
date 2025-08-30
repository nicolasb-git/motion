#!/usr/bin/env python3
"""
Enhanced HTTP Server for Motion Detection Frontend
Comprehensive CORS handling and better error management
"""

import http.server
import socketserver
import os
import sys
from pathlib import Path

class EnhancedCORSHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Comprehensive CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS, PUT, DELETE, HEAD')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Requested-With, Accept, Origin')
        self.send_header('Access-Control-Max-Age', '86400')
        self.send_header('Access-Control-Allow-Credentials', 'false')
        super().end_headers()

    def do_OPTIONS(self):
        # Handle preflight CORS requests
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS, PUT, DELETE, HEAD')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Requested-With, Accept, Origin')
        self.send_header('Access-Control-Max-Age', '86400')
        self.send_header('Access-Control-Allow-Credentials', 'false')
        self.end_headers()

    def do_GET(self):
        # Add CORS headers to all responses
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS, PUT, DELETE, HEAD')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Requested-With, Accept, Origin')
        super().do_GET()

    def log_message(self, format, *args):
        # Suppress server logging for cleaner output
        pass

def main():
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    port = 3000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"Invalid port number: {sys.argv[1]}")
            print("Using default port 3000")

    with socketserver.TCPServer(("", port), EnhancedCORSHTTPRequestHandler) as httpd:
        print(f"🚀 Enhanced Frontend Server Started!")
        print(f"📁 Serving files from: {script_dir}")
        print(f"🌐 Frontend available at: http://localhost:{port}")
        print(f"🔒 Enhanced CORS handling enabled")
        print(f"🔗 Connect to your motion detection API from anywhere!")
        print(f"📱 Mobile-friendly responsive design")
        print(f"⏹️  Press Ctrl+C to stop the server")
        print("-" * 50)
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped by user")
            httpd.shutdown()

if __name__ == "__main__":
    main()
