#!/usr/bin/env python3
"""Mock cheap-tier API that returns HTTP 429, then 200.

Use this to practise failover without burning a real Gemini quota.
It does not talk to Grok. Point a test client at this port, then switch
the next request to your real xAI endpoint.

  python scripts/simulate_429.py
  python scripts/simulate_429.py --fail 2 --port 8765
"""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def make_handler(fail_count: int):
    state = {"left": fail_count}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            print("mock", args[0] if args else format)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0") or 0)
            _ = self.rfile.read(length) if length else b""
            if state["left"] > 0:
                state["left"] -= 1
                body = json.dumps(
                    {
                        "error": {
                            "message": "Resource exhausted (mock 429)",
                            "code": 429,
                        }
                    }
                ).encode()
                self.send_response(429)
                self.send_header("Content-Type", "application/json")
                self.send_header("Retry-After", "1")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                print("returned 429, remaining fails", state["left"])
                return
            body = json.dumps(
                {
                    "id": "mock-ok",
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": "mock cheap tier recovered (use real Grok for the next hop)",
                            }
                        }
                    ],
                }
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"simulate_429 ready\n")

    return Handler


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--fail", type=int, default=1, help="how many 429s before 200")
    args = p.parse_args()
    httpd = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(args.fail))
    print(f"listening on http://127.0.0.1:{args.port}  fail={args.fail}")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
