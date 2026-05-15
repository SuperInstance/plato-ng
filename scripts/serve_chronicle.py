#!/usr/bin/env python3
"""serve_chronicle.py — Static HTTP server for Oracle1 chronicle & demos.

Launches a nohup-ready HTTP server serving /tmp/plato-ng-repo/static/.
Tries port 4051 by default; falls back to 4052-4055 if busy.

Usage:
  python3 scripts/serve_chronicle.py &              # daemonize
  python3 scripts/serve_chronicle.py --port 5050    # custom port
"""

import os, sys, http.server, socketserver, logging

STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
DEFAULT_PORT = 4051
INDEX_PATH = os.path.join(STATIC_DIR, "index.html")


class ChroniclerHandler(http.server.SimpleHTTPRequestHandler):
    """Custom handler that serves from the static dir and adds CORS headers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def log_message(self, fmt, *args):
        """Log to stdout like any nohup-friendly daemon."""
        logging.info(f"[{self.log_date_time_string()}] {self.address_string()} - {fmt % args}")


def find_available_port(start, max_tries=5):
    """Try ports starting from `start`, return first available."""
    for port in range(start, start + max_tries):
        try:
            with socketserver.TCPServer(("0.0.0.0", port), ChroniclerHandler) as test:
                test.server_close()
            return port
        except OSError:
            continue
    raise RuntimeError(f"No available ports in range {start}-{start + max_tries - 1}")


def main():
    port = DEFAULT_PORT
    if "--port" in sys.argv:
        idx = sys.argv.index("--port")
        if idx + 1 < len(sys.argv):
            port = int(sys.argv[idx + 1])
    else:
        # Auto-find available port if default is busy
        port = find_available_port(port)

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        stream=sys.stdout,
    )

    with socketserver.TCPServer(("0.0.0.0", port), ChroniclerHandler) as httpd:
        print(f"\n🔮 Oracle1 Chronicle HTTP Server")
        print(f"  URL:     http://localhost:{port}")
        print(f"  Dir:     {STATIC_DIR}")
        print(f"  PID:     {os.getpid()}")
        print(f"  Daemon:  nohup-ready (python3 scripts/serve_chronicle.py &)")
        print()
        httpd.serve_forever()


if __name__ == "__main__":
    main()
