from __future__ import annotations

import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from simulate_429 import make_handler  # noqa: E402


def test_config_yaml_has_routing():
    import yaml

    data = yaml.safe_load((ROOT / "templates" / "config.yaml").read_text(encoding="utf-8"))
    assert data["model"]["provider"]
    assert data["fallback_providers"][0]["provider"] == "xai-oauth"


def test_schemas_are_json():
    files = list((ROOT / "templates" / "schemas").glob("*.json"))
    assert files
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "$schema" in data or "properties" in data


def test_env_example_has_empty_values():
    text = (ROOT / "templates" / "env.example").read_text(encoding="utf-8")
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        _, _, val = s.partition("=")
        assert val.strip() == ""


def test_simulate_429_then_200():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(1))
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{port}/"
    try:
        try:
            urllib.request.urlopen(url, data=b"{}", timeout=3)
            raise AssertionError("expected 429")
        except urllib.error.HTTPError as e:
            assert e.code == 429
        with urllib.request.urlopen(url, data=b"{}", timeout=3) as resp:
            assert resp.status == 200
    finally:
        httpd.shutdown()


def test_check_profiles_missing_and_ok(tmp_path):
    import doctor as doctor_mod

    missing = doctor_mod.check_profiles(tmp_path)
    assert set(missing) == set(doctor_mod.EXPECTED_PROFILES)
    for name in doctor_mod.EXPECTED_PROFILES:
        (tmp_path / name).mkdir()
    assert doctor_mod.check_profiles(tmp_path) == []

