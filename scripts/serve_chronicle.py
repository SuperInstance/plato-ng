#!/usr/bin/env python3
"""serve_chronicle.py — Static file server for fleet-chronicle web pages.

Serves the fleet-chronicle directory on port 4051.
No regeneration needed — pages render client-side from JSONL data.

Usage: python3 scripts/serve_chronicle.py &
"""

import http.server
import socketserver
import os
import sys

# Serve from the fleet-chronicle repo root
CHRONICLE_DIR = "/tmp/fleet-chronicle"
PORT = 4051

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=CHRONICLE_DIR, **kwargs)
    
    def log_message(self, format, *args):
        pass  # Quiet

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

if __name__ == "__main__":
    os.chdir(CHRONICLE_DIR)
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"Serving fleet-chronicle on http://localhost:{PORT}")
        sys.stdout.flush()
        httpd.serve_forever()
