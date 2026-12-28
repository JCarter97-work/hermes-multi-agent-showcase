#!/usr/bin/env python3
"""Mock cheap-tier API that returns HTTP 429, then 200. Plus an offline failover demo.

Server mode (practise failover without burning a real Gemini quota):

  python scripts/simulate_429.py
  python scripts/simulate_429.py --fail 2 --port 8765

Demo mode (one command, no network, no keys, exits by itself):

  python scripts/simulate_429.py --demo

Demo mode starts the mock cheap tier and a mock Grok fallback on 127.0.0.1,
sends a Blender JSON-repair turn to the cheap tier, gets HTTP 429, switches
once (api_max_retries: 1), and resends the SAME transcript to the fallback.
It checks that every earlier message, including the tool result, arrived
unchanged. Exit code 0 means the switch happened and context was preserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def make_handler(fail_count: int, quiet: bool = False):
    state = {"left": fail_count}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            if not quiet:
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
                if not quiet:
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


# ---------------------------------------------------------------- demo mode

BROKEN_SCENE = {
    "episode_id": "ep-001",
    "scene_id": "demo-map-board-wide",
    "blender_script": "public_demo_map_board.py",
    "output": "sample-frame.png",
}

REPAIRED_SCENE = {
    "episode_id": "ep-001",
    "scene_id": "demo-map-board-wide",
    "blender_script": "public_demo_map_board.py",
    "camera": {"name": "Cam_Wide", "lens_mm": 35},
    "output": {"format": "png", "relpath": "docs/assets/sample-board.png"},
}

DEMO_TRANSCRIPT = [
    {
        "role": "system",
        "content": "You are Aelfwyn. Repair Blender scene JSON against blender_scene.schema.json.",
    },
    {
        "role": "user",
        "content": "Repair this scene JSON. Keep episode_id ep-001.",
    },
    {
        "role": "assistant",
        "content": "",
        "tool_calls": [
            {
                "id": "call_read_scene",
                "type": "function",
                "function": {"name": "read_file", "arguments": "{\"path\": \"scene.json\"}"},
            }
        ],
    },
    {
        "role": "tool",
        "tool_call_id": "call_read_scene",
        "content": json.dumps(BROKEN_SCENE, sort_keys=True),
    },
]


def transcript_fingerprint(messages: list) -> str:
    blob = json.dumps(messages, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()[:12]


def make_fallback_handler(received: list):
    class Fallback(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            pass

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except ValueError:
                payload = {}
            received.append(payload)
            body = json.dumps(
                {
                    "id": "mock-grok",
                    "model": payload.get("model", "grok-4.6"),
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": json.dumps(REPAIRED_SCENE),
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

    return Fallback


def _post(url: str, payload: dict) -> tuple[int, dict]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8") or "{}")


def _serve(handler) -> tuple[ThreadingHTTPServer, str]:
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}/"


def run_demo(grok_model: str = "grok-4.6", out=print) -> int:
    transcript = json.loads(json.dumps(DEMO_TRANSCRIPT))  # deep copy
    before = transcript_fingerprint(transcript)
    cheap, cheap_url = _serve(make_handler(1, quiet=True))
    received: list = []
    fallback, fallback_url = _serve(make_fallback_handler(received))
    try:
        out("offline 429 failover demo (mock servers on 127.0.0.1, no keys, no quota)")
        out("")
        out(f"context before call: {len(transcript)} messages, fingerprint {before}")
        for m in transcript:
            label = m["role"] + (" (tool result)" if m["role"] == "tool" else "")
            text = m.get("content") or json.dumps(m.get("tool_calls"))
            out(f"  {label}: {text}")
        out("")

        out("1. POST turn to mock cheap tier (gemini)")
        status, body = _post(cheap_url, {"model": "gemini-3-pro-preview", "messages": transcript})
        if status != 429:
            out(f"   unexpected HTTP {status}; expected 429")
            return 1
        out(f"   gemini: HTTP {status} {body.get('error', {}).get('message', '')}")
        out("   agent.api_max_retries: 1 -> do not retry Gemini, switch now")
        out("")

        out(f"2. switch: fallback_providers[0] = xai-oauth {grok_model} (mock)")
        status, body = _post(fallback_url, {"model": grok_model, "messages": transcript})
        if status != 200 or not received:
            out(f"   fallback returned HTTP {status}")
            return 1
        got = received[-1].get("messages", [])
        after = transcript_fingerprint(got)
        out(f"   fallback received {len(got)} messages, fingerprint {after}")
        kept = got == transcript
        out(f"   same transcript, prior tool JSON kept: {'yes' if kept else 'NO'}")
        reply = body["choices"][0]["message"]["content"]
        out(f"   grok (mock): {reply}")
        transcript.append({"role": "assistant", "content": reply})
        out("")

        repaired = json.loads(reply)
        ok = kept and repaired.get("camera", {}).get("name") == "Cam_Wide"
        out(f"context after switch: {len(transcript)} messages (the {len(got)} earlier ones unchanged)")
        out("result: " + ("failover ok, context preserved" if ok else "FAIL context or repair mismatch"))
        return 0 if ok else 1
    finally:
        cheap.shutdown()
        fallback.shutdown()
        cheap.server_close()
        fallback.server_close()


def main() -> None:
    p = argparse.ArgumentParser(description="Mock 429 server, or --demo for an offline failover demo.")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--fail", type=int, default=1, help="how many 429s before 200")
    p.add_argument(
        "--demo",
        action="store_true",
        help="run the offline 429 -> fallback demo with context preserved, then exit",
    )
    p.add_argument("--grok-model", default="grok-4.6", help="model name shown for the mock fallback")
    args = p.parse_args()
    if args.demo:
        raise SystemExit(run_demo(args.grok_model))
    httpd = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(args.fail))
    print(f"listening on http://127.0.0.1:{args.port}  fail={args.fail}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
