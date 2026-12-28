#!/usr/bin/env python3
"""Health check: YAML parse, .gitignore, env names (not values), local llama port,
xAI reachability, and a secret-string scan of the repo (including .github).

Never prints secret values or their lengths.
Runtime: Python 3.10+ stdlib only. Full YAML parsing uses PyYAML when installed.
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
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
]
SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules", ".pytest_cache"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".gguf", ".safetensors"}
YAML_SUFFIXES = {".yaml", ".yml"}


def check_yaml(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore
    except ImportError:
        # No parser available: fall back to a shape check for the routing template.
        if path.name == "config.yaml" and (
            "model:" not in text or "fallback_providers:" not in text
        ):
            return "FAIL yaml shape"
        return "warn yaml not parsed (PyYAML not installed)"
    try:
        data = yaml.safe_load(text)
    except Exception as e:
        mark = getattr(e, "problem_mark", None)
        where = f" at line {mark.line + 1}" if mark is not None else ""
        return f"FAIL yaml parse: {type(e).__name__}{where}"
    if not isinstance(data, dict):
        return "FAIL yaml: top level is not a mapping"
    if path.name == "config.yaml" and (
        "model" not in data or "fallback_providers" not in data
    ):
        return "FAIL yaml shape: missing model or fallback_providers"
    return "ok yaml"


def yaml_files() -> list[Path]:
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in YAML_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        files.append(path)
    return files


def check_gitignore() -> str:
    gi = ROOT / ".gitignore"
    if not gi.exists():
        return "FAIL missing .gitignore"
    lines = {ln.strip() for ln in gi.read_text(encoding="utf-8").splitlines()}
    missing = [name for name in (".env", "auth.json") if name not in lines]
    if missing:
        return "FAIL .gitignore does not list: " + ", ".join(missing)
    return "ok .gitignore lists .env and auth.json"


def env_present(name: str) -> str:
    val = os.environ.get(name, "")
    return f"{name}={'set' if val.strip() else 'missing'}"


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
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                hits.append(str(rel))
                break
    return hits


EXPECTED_PROFILES = ("wren", "jobbsie", "bia", "aelfwyn", "pip", "comfy")


def default_hermes_home() -> Path:
    """Default Hermes home. Same rule as scripts/setup.py.

    1. $HERMES_HOME if set.
    2. Windows: %LOCALAPPDATA%\\hermes.
    3. macOS / Linux: ~/.hermes.
    """
    env = os.environ.get("HERMES_HOME", "").strip()
    if env:
        return Path(env).expanduser()
    if os.name == "nt" or sys.platform.startswith("win"):
        local = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local) / "hermes"
    return Path.home() / ".hermes"


def default_profiles_dir() -> Path:
    return default_hermes_home() / "profiles"


def check_profiles(base: Path | None = None) -> list[str]:
    """Folder names only. Never reads .env or config.yaml."""
    root = base if base is not None else default_profiles_dir()
    missing = []
    for name in EXPECTED_PROFILES:
        if not (root / name).is_dir():
            missing.append(name)
    return missing


def main() -> int:
    p = argparse.ArgumentParser(description="Offline-friendly health check for this template.")
    p.add_argument("--offline", action="store_true", help="skip the xAI reachability check")
    p.add_argument(
        "--check-profiles",
        action="store_true",
        help="Look for the six profile folders. Does not read secrets.",
    )
    p.add_argument("--hermes-home", type=Path, default=None, help="override the Hermes home")
    args = p.parse_args()
    fail = 0

    cfg = ROOT / "templates" / "config.yaml"
    if not cfg.exists():
        print("config FAIL missing templates/config.yaml")
        fail = 1
    for path in yaml_files():
        status = check_yaml(path)
        print("yaml", path.relative_to(ROOT), status)
        if status.startswith("FAIL"):
            fail = 1

    gi = check_gitignore()
    print(gi)
    if gi.startswith("FAIL"):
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
        print("ok secret scan (including .github)")

    if args.check_profiles:
        base = (args.hermes_home.expanduser() / "profiles") if args.hermes_home else None
        where = base if base is not None else default_profiles_dir()
        missing = check_profiles(base)
        if missing:
            print(f"warn missing profile folders in {where}:", ", ".join(missing))
        else:
            print(f"ok six profile folders in {where}")
    print("next: copy templates/env.example into each profile .env and fill keys locally")
    return fail


if __name__ == "__main__":
    raise SystemExit(main())
