"""
simulate_live_feed.py

Simple runner that periodically writes simulated live updates to `live_data.json`.
Run: python simulate_live_feed.py --count 100 --interval 1.0

It uses `data.disaster_data.zones` as the source of zone names and emits
small random perturbations to risk, congestion and reports population.
"""

import argparse
import json
import random
import time
from datetime import datetime
from pathlib import Path
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
from typing import List

from data.disaster_data import zones

OUTFILE = Path("live_data.json")

# broadcaster for SSE / HTTP
_LATEST: List[dict] = []
_COND = threading.Condition()


class SimpleSSEHandler(BaseHTTPRequestHandler):
    def _send_headers(self, status=200, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-type", content_type)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/latest":
            try:
                with _COND:
                    data = json.dumps(_LATEST[-50:])
                self._send_headers(200, "application/json")
                self.wfile.write(data.encode("utf-8"))
            except Exception:
                self._send_headers(500)
        elif parsed.path == "/stream":
            # Server-Sent Events stream
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            # Keep connection open and send events as they arrive
            try:
                last_index = 0
                while True:
                    with _COND:
                        while len(_LATEST) <= last_index:
                            _COND.wait(timeout=10)
                        # send new events
                        for ev in _LATEST[last_index:]:
                            payload = json.dumps(ev)
                            msg = f"data: {payload}\n\n"
                            self.wfile.write(msg.encode("utf-8"))
                            self.wfile.flush()
                        last_index = len(_LATEST)
            except Exception:
                return
        else:
            self._send_headers(404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/push":
            # Read content-length and parse JSON
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length) if length > 0 else b""
            try:
                obj = json.loads(body.decode('utf-8'))
                # append to file and broadcast
                append_update(obj)
                self._send_headers(200, "application/json")
                self.wfile.write(json.dumps({"ok": True}).encode('utf-8'))
            except Exception:
                self._send_headers(400)
        else:
            self._send_headers(404)


def start_http_server(host: str = "0.0.0.0", port: int = 8765):
    server = HTTPServer((host, port), SimpleSSEHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def sample_update():
    # pick a zone and produce small changes
    zone = random.choice(list(zones.keys()))
    base = zones[zone]
    # small random walk for risk and congestion
    risk = max(0.0, min(1.0, base.get("risk", 0.5) + random.uniform(-0.05, 0.05)))
    traffic = max(0.0, min(1.0, base.get("traffic_congestion", 0.5) + random.uniform(-0.05, 0.05)))
    population = base.get("population", 0) + random.randint(-5, 5)
    update = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "zone": zone,
        "risk": round(risk, 3),
        "traffic_congestion": round(traffic, 3),
        "population": int(population)
    }
    return update


def append_update(update):
    # keep as a JSON array file for compatibility
    data = []
    if OUTFILE.exists():
        try:
            with OUTFILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
                # if existing file stored a single object (dict), normalize to list
                if isinstance(data, dict):
                    data = [data]
        except Exception:
            data = []
    data.append(update)
    with OUTFILE.open("w", encoding="utf-8") as f:
        json.dump(data[-200:], f, indent=2)
    # publish to in-memory broadcaster and notify SSE clients
    with _COND:
        _LATEST.append(update)
        # keep memory bounded
        if len(_LATEST) > 1000:
            del _LATEST[:-1000]
        _COND.notify_all()


def main(count: int = 100, interval: float = 1.0):
    print(f"Simulating {count} updates, interval={interval}s -> {OUTFILE}")
    # If requested via env var or global, the HTTP server can be started by caller
    for i in range(count):
        upd = sample_update()
        append_update(upd)
        print(f"[{i+1}/{count}] {upd['timestamp']} {upd['zone']} risk={upd['risk']} traffic={upd['traffic_congestion']}")
        time.sleep(interval)
    print("Done")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate live disaster feed")
    parser.add_argument("--count", type=int, default=100, help="Number of updates to write")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between updates")
    parser.add_argument("--serve", action="store_true", help="Start HTTP server for /latest and /stream")
    parser.add_argument("--port", type=int, default=8765, help="Port for HTTP server when --serve is used")
    args = parser.parse_args()
    if args.serve:
        srv = start_http_server(port=int(args.port))
        print(f"HTTP server started on port {args.port} — endpoints: /latest, /stream")
        # If no updates requested, keep server running until interrupted
        if args.count == 0:
            try:
                print("Server running — press Ctrl+C to stop")
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("Server stopped")
                sys.exit(0)
    main(count=args.count, interval=args.interval)
