#!/usr/bin/env python3
"""Idempotent bootstrap: create six Hermes profiles and install configs.

Does not write API keys. Does not overwrite an existing config.yaml unless --force.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PROFILES = ("wren", "jobbsie", "bia", "aelfwyn", "pip", "comfy")
ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "config.yaml"
ENV_EXAMPLE = ROOT / "templates" / "env.example"


def hermes_home() -> Path:
    local = Path.home() / "AppData" / "Local" / "hermes"
    if local.exists():
        return local
    return Path.home() / ".hermes"


def which_hermes() -> str | None:
    return shutil.which("hermes")


def create_profile(name: str, dry: bool) -> None:
    exe = which_hermes()
    if not exe:
        print(f"skip create {name}: hermes CLI not on PATH")
        return
    cmd = [exe, "profile", "create", name, "--no-credentials"]
    print("run:", " ".join(cmd))
    if dry:
        return
    subprocess.run(cmd, check=False)


def install_config(name: str, dest_root: Path, force: bool, dry: bool) -> None:
    dest = dest_root / "profiles" / name / "config.yaml"
    dest.parent.mkdir(parents=True, exist_ok=True)
    env_dest = dest.parent / ".env"
    env_example_dest = dest.parent / "env.example"
    if dest.exists() and not force:
        print(f"keep existing {dest}")
    else:
        print(f"write {dest}")
        if not dry:
            shutil.copy2(TEMPLATE, dest)
    if not env_dest.exists():
        print(f"write {env_example_dest} (fill locally, never commit)")
        if not dry:
            shutil.copy2(ENV_EXAMPLE, env_example_dest)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force", action="store_true", help="overwrite existing config.yaml")
    p.add_argument("--hermes-home", type=Path, default=None)
    args = p.parse_args()
    home = args.hermes_home or hermes_home()
    print("HERMES_HOME", home)
    if not TEMPLATE.exists():
        print("missing templates/config.yaml", file=sys.stderr)
        return 1
    for name in PROFILES:
        create_profile(name, args.dry_run)
        install_config(name, home, args.force, args.dry_run)
    print("done. put keys in each profile .env, never in git.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
