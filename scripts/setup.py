#!/usr/bin/env python3
"""Idempotent bootstrap: create six Hermes profiles and install per-agent configs.

Writes one config per agent from templates/config.yaml:
- each cloud agent gets its own Gemini id (see docs/per-agent-models.md)
- Jobbsie pins grok-4.7 as its Grok fallback
- Pip is strictly local-only (local Qwen, no Gemini, no Grok)

Does not write API keys. Does not overwrite an existing config.yaml unless --force.
Runtime: Python 3.10+ stdlib only.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PROFILES = ("wren", "jobbsie", "bia", "aelfwyn", "pip", "comfy")
ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "config.yaml"
ENV_EXAMPLE = ROOT / "templates" / "env.example"

LOCAL_MODEL = "Qwen3-Coder-30B-A3B-Instruct-Q4_K_M"
LOCAL_BASE_URL = "http://127.0.0.1:18434/v1"

# Gemini id per cloud agent, and the Grok fallback id. Pip is handled separately.
AGENT_MODELS = {
    "wren": {"gemini": "gemini-3.8-flash", "grok": "grok-4.6"},
    "jobbsie": {"gemini": "gemini-3-flash", "grok": "grok-4.7"},
    "bia": {"gemini": "gemini-2.5-flash", "grok": "grok-4.6"},
    "aelfwyn": {"gemini": "gemini-3-pro-preview", "grok": "grok-4.6"},
    "comfy": {"gemini": "gemini-2.5-flash-lite", "grok": "grok-4.6"},
}

PIP_CONFIG = f"""# Sanitized Hermes profile config for Pip (no secrets).
# Pip is strictly local-only: local Qwen on llama.cpp. No Gemini, no Grok.
# Keys, if your local server needs one, go in this profile's .env. Never in git.

model:
  provider: llamacpp
  default: {LOCAL_MODEL}
  base_url: {LOCAL_BASE_URL}
  api_mode: chat_completions

fallback_providers: []

auxiliary:
  compression:
    provider: llamacpp
    model: {LOCAL_MODEL}
    base_url: {LOCAL_BASE_URL}
    api_mode: chat_completions
  title_generation:
    enabled: true
    provider: llamacpp
    model: {LOCAL_MODEL}
    base_url: {LOCAL_BASE_URL}
    api_mode: chat_completions
  transient_retries: 0

agent:
  api_max_retries: 1

fallback:
  min_switch_reset_seconds: 0
"""


def hermes_home() -> Path:
    """Default Hermes home. Same rule as scripts/doctor.py.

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


def which_hermes() -> str | None:
    return shutil.which("hermes")


def _replace_once(text: str, pattern: str, repl: str, what: str) -> str:
    new, n = re.subn(pattern, repl, text, count=1, flags=re.MULTILINE)
    if n != 1:
        raise ValueError(f"templates/config.yaml: could not find {what}")
    return new


def render_config(name: str, template_text: str) -> str:
    """Return the config.yaml text for one agent."""
    if name == "pip":
        return PIP_CONFIG
    if name not in AGENT_MODELS:
        raise ValueError(f"unknown profile {name}")
    spec = AGENT_MODELS[name]
    text = template_text
    # Main model: the first "  default:" line under model:.
    text = _replace_once(
        text,
        r"^(  default:\s*).*$",
        lambda m: f"{m.group(1)}{spec['gemini']}",
        "model.default",
    )
    # First fallback: xai-oauth block's model line.
    text = _replace_once(
        text,
        r"^( *\- provider:\s*xai-oauth\s*\n\s+model:\s*).*$",
        lambda m: f"{m.group(1)}{spec['grok']}",
        "fallback_providers xai-oauth model",
    )
    header = f"# Profile: {name}. Gemini {spec['gemini']}, Grok fallback {spec['grok']}.\n"
    return header + text


def create_profile(name: str, home: Path, dry: bool, have_cli: bool) -> str:
    """Return 'ok', 'exists', 'skipped', or 'failed'."""
    profile_dir = home / "profiles" / name
    if profile_dir.is_dir():
        print(f"profile {name}: folder already exists")
        return "exists"
    if not have_cli:
        print(f"profile {name}: hermes CLI not on PATH, cannot create it (config still written)")
        return "skipped"
    cmd = ["hermes", "profile", "create", name, "--no-credentials"]
    print("run:", " ".join(cmd))
    if dry:
        return "ok"
    try:
        proc = subprocess.run(
            [which_hermes() or "hermes", *cmd[1:]],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as e:
        print(f"FAIL profile {name}: could not run hermes ({type(e).__name__})", file=sys.stderr)
        return "failed"
    if proc.returncode == 0 or profile_dir.is_dir():
        return "ok"
    detail = (proc.stderr or proc.stdout or "").strip().splitlines()
    tail = f": {detail[-1][:200]}" if detail else ""
    print(f"FAIL profile {name}: hermes exited {proc.returncode}{tail}", file=sys.stderr)
    return "failed"


def install_config(name: str, dest_root: Path, template_text: str, force: bool, dry: bool) -> None:
    dest = dest_root / "profiles" / name / "config.yaml"
    env_dest = dest.parent / ".env"
    env_example_dest = dest.parent / "env.example"
    content = render_config(name, template_text)
    if not dry:
        dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force:
        print(f"keep existing {dest}")
    else:
        print(f"write {dest} ({'local-only' if name == 'pip' else name})")
        if not dry:
            dest.write_text(content, encoding="utf-8")
    if not env_dest.exists() and not env_example_dest.exists():
        print(f"write {env_example_dest} (fill locally, never commit)")
        if not dry:
            shutil.copy2(ENV_EXAMPLE, env_example_dest)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force", action="store_true", help="overwrite existing config.yaml")
    p.add_argument("--hermes-home", type=Path, default=None)
    args = p.parse_args()
    home = (args.hermes_home or hermes_home()).expanduser()
    print("HERMES_HOME", home)
    if not TEMPLATE.exists():
        print("missing templates/config.yaml", file=sys.stderr)
        return 1
    template_text = TEMPLATE.read_text(encoding="utf-8")
    try:
        for name in PROFILES:
            render_config(name, template_text)
    except ValueError as e:
        print(f"FAIL {e}", file=sys.stderr)
        return 1

    have_cli = which_hermes() is not None
    results: dict[str, str] = {}
    for name in PROFILES:
        results[name] = create_profile(name, home, args.dry_run, have_cli)
        install_config(name, home, template_text, args.force, args.dry_run)

    failed = [n for n, r in results.items() if r == "failed"]
    skipped = [n for n, r in results.items() if r == "skipped"]
    if skipped:
        print(
            "warn: hermes CLI not on PATH, so these profiles were not created:",
            ", ".join(skipped),
        )
        print("      install Hermes Agent, then run this script again, or create them with:")
        for n in skipped:
            print(f"      hermes profile create {n} --no-credentials")
    if failed:
        print("FAIL: profile creation failed for:", ", ".join(failed), file=sys.stderr)
        print("      configs were still written. Fix the hermes error and rerun.", file=sys.stderr)
        return 1
    print("done. put keys in each profile .env, never in git.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
