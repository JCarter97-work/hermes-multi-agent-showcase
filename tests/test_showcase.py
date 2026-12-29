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



# ---------------------------------------------------------------- schema examples

import re  # noqa: E402

SCHEMA_PATH = ROOT / "templates" / "schemas" / "blender_scene.schema.json"
JSON_BLOCK = re.compile(r"```json\s*\n(.*?)```", re.DOTALL)


def _type_ok(value, expected):
    if expected == "object":
        return isinstance(value, dict)
    if expected == "string":
        return isinstance(value, str)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return True


def schema_errors(instance, schema, path="$"):
    """Tiny stdlib checker for the subset of JSON Schema this repo uses."""
    errors = []
    if "type" in schema and not _type_ok(instance, schema["type"]):
        return [f"{path}: expected {schema['type']}"]
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: not in enum")
    if isinstance(instance, str):
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: does not match {schema['pattern']}")
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: too short")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: too long")
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: below minimum")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: above maximum")
    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required {key}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in instance:
                if key not in props:
                    errors.append(f"{path}: unexpected key {key}")
        for key, sub in props.items():
            if key in instance:
                errors.extend(schema_errors(instance[key], sub, f"{path}.{key}"))
    return errors


def _schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _json_blocks(rel):
    text = (ROOT / rel).read_text(encoding="utf-8")
    return [json.loads(b) for b in JSON_BLOCK.findall(text)]


def test_sample_episode_matches_schema():
    data = json.loads((ROOT / "docs" / "assets" / "sample-episode.json").read_text(encoding="utf-8"))
    assert schema_errors(data, _schema()) == []


def test_json_repair_examples_match_schema():
    schema = _schema()
    for rel in ("README.md", "docs/examples/json-repair.md"):
        blocks = _json_blocks(rel)
        assert len(blocks) == 2, f"{rel}: expected a broken and a repaired block"
        broken, repaired = blocks
        assert schema_errors(broken, schema), f"{rel}: broken example should fail the schema"
        assert schema_errors(repaired, schema) == [], f"{rel}: repaired example fails the schema"
        assert repaired["episode_id"] == "ep-001"


def test_schema_checker_rejects_bad_episode_id():
    data = json.loads((ROOT / "docs" / "assets" / "sample-episode.json").read_text(encoding="utf-8"))
    data["episode_id"] = "demo-001"
    assert schema_errors(data, _schema())


# ---------------------------------------------------------------- setup.py


def test_setup_writes_per_agent_configs(tmp_path):
    import yaml
    import setup as setup_mod

    template = (ROOT / "templates" / "config.yaml").read_text(encoding="utf-8")
    expected = {
        "wren": ("gemini-3.8-flash", "grok-4.6"),
        "jobbsie": ("gemini-3-flash", "grok-4.7"),
        "bia": ("gemini-2.5-flash", "grok-4.6"),
        "aelfwyn": ("gemini-3-pro-preview", "grok-4.6"),
        "comfy": ("gemini-2.5-flash-lite", "grok-4.6"),
    }
    for name, (gemini, grok) in expected.items():
        data = yaml.safe_load(setup_mod.render_config(name, template))
        assert data["model"]["provider"] == "gemini"
        assert data["model"]["default"] == gemini
        assert data["fallback_providers"][0]["model"] == grok

    pip_text = setup_mod.render_config("pip", template)
    pip = yaml.safe_load(pip_text)
    assert pip["model"]["provider"] == "llamacpp"
    assert pip["fallback_providers"] == []
    body = "\n".join(ln for ln in pip_text.splitlines() if not ln.lstrip().startswith("#"))
    assert "gemini" not in body.lower()
    assert "grok" not in body.lower()
    assert "xai" not in body.lower()
    assert pip["auxiliary"]["compression"]["provider"] == "llamacpp"
    assert pip["auxiliary"]["title_generation"]["provider"] == "llamacpp"


def test_setup_and_doctor_share_default_home(monkeypatch, tmp_path):
    import doctor as doctor_mod
    import setup as setup_mod

    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "custom"))
    assert setup_mod.hermes_home() == doctor_mod.default_hermes_home()
    monkeypatch.delenv("HERMES_HOME")
    assert setup_mod.hermes_home() == doctor_mod.default_hermes_home()
    assert doctor_mod.default_profiles_dir() == doctor_mod.default_hermes_home() / "profiles"


def test_setup_reports_failed_profile_creation(monkeypatch, tmp_path, capsys):
    import subprocess
    import setup as setup_mod

    monkeypatch.setattr(setup_mod, "which_hermes", lambda: "/fake/hermes")

    def fake_run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, 2, stdout="", stderr="boom")

    monkeypatch.setattr(setup_mod.subprocess, "run", fake_run)
    monkeypatch.setattr(sys, "argv", ["setup.py", "--hermes-home", str(tmp_path)])
    assert setup_mod.main() == 1
    err = capsys.readouterr().err
    assert "profile creation failed" in err
    # configs are still written so the operator can finish by hand
    assert (tmp_path / "profiles" / "pip" / "config.yaml").exists()


# ---------------------------------------------------------------- 429 demo


def test_simulate_429_demo_preserves_context(capsys):
    import simulate_429

    assert simulate_429.run_demo() == 0
    out = capsys.readouterr().out
    assert "HTTP 429" in out
    assert "same transcript, prior tool JSON kept: yes" in out
    assert "failover ok, context preserved" in out


# ---------------------------------------------------------------- doctor.py


def test_doctor_env_status_hides_length(monkeypatch):
    import doctor as doctor_mod

    monkeypatch.setenv("GEMINI_API_KEY", "placeholder-value")
    assert doctor_mod.env_present("GEMINI_API_KEY") == "GEMINI_API_KEY=set"


def test_doctor_flags_invalid_yaml(tmp_path):
    import doctor as doctor_mod

    try:
        import yaml  # noqa: F401
    except ImportError:
        return
    bad = tmp_path / "bad.yaml"
    bad.write_text("model: [unclosed\n  - x: :\n", encoding="utf-8")
    assert doctor_mod.check_yaml(bad).startswith("FAIL")


def test_doctor_scans_github_dir():
    import doctor as doctor_mod

    assert ".github" not in doctor_mod.SKIP_DIRS


# ---------------------------------------------------------------- blender demo JSON


def test_map_board_reads_sample_episode():
    import ast

    src = (ROOT / "scripts" / "public_demo_map_board.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    wanted = {"load_episode", "parse_args"}
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
    assert {f.name for f in funcs} == wanted
    ns = {"json": json, "Path": Path, "ROOT": ROOT, "argparse": __import__("argparse"), "sys": sys}
    exec(compile(ast.Module(body=funcs, type_ignores=[]), "map_board", "exec"), ns)
    ep = ns["load_episode"](ROOT / "docs" / "assets" / "sample-episode.json")
    assert ep["episode_id"] == "ep-001"
    assert ep["camera_name"] == "Cam_Wide"
    assert ep["lens_mm"] == 35
    assert ep["out"] == ROOT / "docs" / "assets" / "sample-board.png"
    args = ns["parse_args"](["blender", "--python", "x.py", "--", "--episode", "docs/assets/sample-episode.json"])
    assert args.episode == Path("docs/assets/sample-episode.json")
    assert ns["parse_args"](["blender", "--python", "x.py"]).episode is None


def test_offline_walkthrough(capsys, monkeypatch):
    import demo

    monkeypatch.setattr(sys, "argv", ["demo.py"])
    demo.main()
    out = capsys.readouterr().out
    for name in ("Hermes Wren Calder", "Hermes Jobbsie", "Hermes Bia",
                 "Hermes Ælfwyn", "Pip", "Hermes Comfy"):
        assert name in out
    assert "jobbsie -> wren" in out
    assert "failover ok, context preserved" in out
