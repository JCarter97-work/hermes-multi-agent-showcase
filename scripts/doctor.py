#!/usr/bin/env python3
"""Health check: YAML, env names (not values), local llama port, xAI reachability, secret scan.

Never prints secret values.
"""
from __future__ import annotations

import argparse
import os
import re
import socket
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"xai-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
]
SKIP_DIRS = {".git", "__pycache__", ".github"}


def check_yaml(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        yaml.safe_load(text)
        return "ok yaml"
    except ImportError:
        if "model:" not in text or "fallback_providers:" not in text:
            return "FAIL yaml shape"
        return "ok yaml-shape (PyYAML not installed)"
    except Exception as e:
        return f"FAIL yaml parse: {type(e).__name__}"


def env_present(name: str) -> str:
    val = os.environ.get(name, "")
    if val.strip():
        return f"{name}=set({len(val)})"
    return f"{name}=missing"


def port_open(host: str, port: int, timeout: float = 1.5) -> str:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return f"ok {host}:{port} listening"
    except OSError:
        return f"warn {host}:{port} not listening"


def ping_xai(offline: bool) -> str:
    if offline:
        return "skip xAI (offline)"
    url = "https://api.x.ai/v1/models"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=8) as resp:
            return f"ok xAI HTTP {resp.status} (no token printed)"
    except Exception as e:
        return f"warn xAI unreachable: {type(e).__name__}"


def scan_secrets() -> list[str]:
    hits = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in {".png", ".jpg", ".pdf", ".zip"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                hits.append(str(path.relative_to(ROOT)))
                break
    return hits


EXPECTED_PROFILES = ("wren", "jobbsie", "bia", "aelfwyn", "pip", "comfy")


def default_profiles_dir() -> Path:
    local = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(local) / "hermes" / "profiles"


def check_profiles(base: Path | None = None) -> list[str]:
    """Folder names only. Never reads .env or config.yaml."""
    root = base if base is not None else default_profiles_dir()
    missing = []
    for name in EXPECTED_PROFILES:
        if not (root / name).is_dir():
            missing.append(name)
    return missing


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--offline", action="store_true")
    p.add_argument(
        "--check-profiles",
        action="store_true",
        help="Look for the six profile folders. Does not read secrets.",
    )
    args = p.parse_args()
    fail = 0
    cfg = ROOT / "templates" / "config.yaml"
    print("config", check_yaml(cfg) if cfg.exists() else "FAIL missing templates/config.yaml")
    if not cfg.exists():
        fail = 1
    print(env_present("GEMINI_API_KEY"))
    print(env_present("LLAMACPP_API_KEY"))
    print(port_open("127.0.0.1", 18434))
    print(ping_xai(args.offline))
    hits = scan_secrets()
    if hits:
        print("FAIL secret-like strings in:", ", ".join(hits))
        fail = 1
    else:
        print("ok secret scan")
    if args.check_profiles:
        missing = check_profiles()
        if missing:
            print("warn missing profile folders:", ", ".join(missing))
        else:
            print("ok six profile folders")
    print("next: copy templates/env.example into each profile .env and fill keys locally")
    return fail


if __name__ == "__main__":
    raise SystemExit(main())
