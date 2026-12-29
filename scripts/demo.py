#!/usr/bin/env python3
"""Offline walkthrough of the six-agent desk, and an optional GIF renderer.

    python scripts/demo.py
    python -m pip install pillow
    python scripts/demo.py --gif docs/demo.gif

Model settings come from the setup templates and the handoff from the docs.
The handoff replays a written example; the failover uses local mock servers.
Nothing calls a live model or needs an API key.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import textwrap
from pathlib import Path

import setup
import simulate_429

ROOT = Path(__file__).resolve().parents[1]
COLORS = {
    "text": "#e6edf3",
    "muted": "#a3afbd",
    "title": "#ffffff",
    "blue": "#79c0ff",
    "green": "#7ee787",
    "yellow": "#f2cc60",
    "red": "#ff8b82",
    "purple": "#d2a8ff",
}
WIDTH, HEIGHT = 1000, 680
FONT_SIZE, LINE_HEIGHT = 21, 31

# A line is (text, colour), or a list of such parts.
Line = tuple[str, str] | list[tuple[str, str]]


def model_label(model: str) -> str:
    return "local Qwen" if model == setup.LOCAL_MODEL else model


def overview_scene() -> dict:
    template = setup.TEMPLATE.read_text(encoding="utf-8")
    steps: list = [(900, [("$ python scripts/demo.py", "green")])]
    for i, name in enumerate(setup.PROFILES):
        card = (ROOT / "agents" / f"{name}.md").read_text(encoding="utf-8")
        title, role = card.splitlines()[0].removeprefix("# ").split(" · ", 1)
        cfg = setup.render_config(name, template)
        main = re.search(r"(?m)^model:\n  provider: (\S+)\n  default: (\S+)", cfg).group(2)
        fallbacks = cfg.split("fallback_providers:", 1)[1].split("auxiliary:", 1)[0]
        chain = [main, *re.findall(r"(?m)^    model: (\S+)", fallbacks)]
        last = i == len(setup.PROFILES) - 1
        steps.append((2300 if last else 700, [
            [(title.ljust(20), "blue"), (role, "text")],
            ("   " + " -> ".join(model_label(m) for m in chain), "muted"),
        ]))
    return {"title": "1/3  Six agents and their configured models", "steps": steps}


def handoff_scene() -> dict:
    doc = (ROOT / "docs" / "examples" / "handoff-transcript.md").read_text(encoding="utf-8")
    block = re.search(r"```text\n(.*?)\n```", doc, re.S).group(1)
    messages = block.splitlines()
    steps: list = [(1000, [
        ("Replayed from docs/examples/handoff-transcript.md", "muted"),
        ("", "text"),
    ])]
    for i, line in enumerate(messages):
        sender, target, message = re.match(r"(\S+)\s+→\s+(\S+):\s+(.*)", line).groups()
        last = i == len(messages) - 1
        steps.append((2600 if last else 1400, [
            (f"{sender} -> {target}", "purple" if sender == "operator" else "blue"),
            ("  " + message, "text"),
            ("", "text"),
        ]))
    return {"title": "2/3  Simulated handoff between agents", "steps": steps}


def failover_scene() -> dict:
    raw: list[str] = []
    if simulate_429.run_demo(out=raw.append) != 0:
        raise RuntimeError("Offline failover demo failed:\n" + "\n".join(raw))

    def find(prefix: str) -> str:
        for line in raw:
            if line.strip().startswith(prefix):
                return line.strip()[len(prefix):].strip()
        raise RuntimeError(f"Failover output is missing: {prefix}")

    broken = json.loads(find("tool (tool result):"))
    repaired = json.loads(find("grok (mock):"))
    steps = [
        (1500, [
            ("$ python scripts/simulate_429.py --demo", "green"),
            ("Hermes Ælfwyn: repair a Blender scene.", "text"),
            ("Input has no camera." if "camera" not in broken else "Input has a camera.", "text"),
            ("Context: " + find("context before call:"), "muted"),
            ("", "text"),
        ]),
        (1500, [
            ("Gemini (mock): " + find("gemini:"), "red"),
            ("", "text"),
        ]),
        (1800, [
            ("Switch: " + find("2. switch:"), "yellow"),
            ("Fallback received " + find("fallback received"), "text"),
            ("Same transcript and tool result kept: "
             + find("same transcript, prior tool JSON kept:"), "text"),
            ("", "text"),
        ]),
        (1800, [
            ("Grok (mock) returned:", "purple"),
            (f"  {repaired['episode_id']}: camera {repaired['camera']['name']}, "
             f"{repaired['camera']['lens_mm']} mm", "text"),
            (f"  output: {repaired['output']['relpath']}", "text"),
            ("", "text"),
        ]),
        (2200, [("Result: " + find("result:"), "green")]),
    ]
    return {"title": "3/3  Failover with mock model servers", "steps": steps}


def build_scenes() -> list[dict]:
    return [overview_scene(), handoff_scene(), failover_scene()]


def parts(line: Line) -> list[tuple[str, str]]:
    return [line] if isinstance(line, tuple) else line


def plain(line: Line) -> str:
    return "".join(text for text, _ in parts(line))


def find_fonts(font: str | None, bold: str | None) -> tuple[str, str]:
    if font:
        return font, bold or font
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    pairs = [
        ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"),
        ("/Library/Fonts/Courier New.ttf", "/Library/Fonts/Courier New Bold.ttf"),
        (str(windows / "consola.ttf"), str(windows / "consolab.ttf")),
    ]
    for regular, heavy in pairs:
        if Path(regular).is_file():
            return regular, bold or (heavy if Path(heavy).is_file() else regular)
    raise SystemExit("No monospace font found. Pass --font /path/to/font.ttf.")


def render(scenes: list[dict], destination: Path, font: str | None, bold: str | None) -> None:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise SystemExit("GIF rendering needs Pillow: python -m pip install pillow")

    regular_path, bold_path = find_fonts(font, bold)
    regular = ImageFont.truetype(regular_path, FONT_SIZE)
    heavy = ImageFont.truetype(bold_path, FONT_SIZE)
    small = ImageFont.truetype(regular_path, 17)
    left, top = 32, 118
    cols = int((WIDTH - 2 * left) / regular.getlength("M"))

    frames, durations = [], []
    for scene in scenes:
        visible: list[Line] = []
        for duration, lines in scene["steps"]:
            for line in lines:
                text = plain(line)
                if len(text) <= cols:
                    visible.append(line)
                    continue
                indent = len(text) - len(text.lstrip())
                colour = parts(line)[0][1]
                wrapped = textwrap.wrap(text, cols, initial_indent=" " * indent,
                                        subsequent_indent=" " * (indent + 2))
                visible.extend((part, colour) for part in wrapped)

            im = Image.new("RGB", (WIDTH, HEIGHT), "#0d1117")
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, WIDTH, 48), fill="#161b22")
            for i, colour in enumerate(("#ff5f57", "#febc2e", "#28c840")):
                d.ellipse((24 + i * 28, 17, 38 + i * 28, 31), fill=colour)
            d.text((120, 14), "Hermes multi-agent showcase", font=small, fill=COLORS["muted"])
            d.text((WIDTH - 32, 14), "OFFLINE DEMO", font=small, fill=COLORS["yellow"], anchor="ra")
            d.text((left, 68), scene["title"], font=heavy, fill=COLORS["title"])
            for i, line in enumerate(visible):
                y = top + i * LINE_HEIGHT
                if y + LINE_HEIGHT > HEIGHT - 40:
                    raise RuntimeError(f"Scene has too many lines: {scene['title']}")
                x = left
                for text, colour in parts(line):
                    d.text((x, y), text, font=regular, fill=COLORS[colour])
                    x += regular.getlength(text)
            d.line((0, HEIGHT - 40, WIDTH, HEIGHT - 40), fill="#30363d")
            d.text((left, HEIGHT - 30), "No live models. No API keys. No quota used.",
                   font=small, fill=COLORS["muted"])
            frames.append(im.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
            durations.append(duration)

    destination.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(destination, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, optimize=True, disposal=1)
    print(f"Wrote {destination} ({destination.stat().st_size / 1024:.0f} KB, "
          f"{sum(durations) / 1000:.1f} s)")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--gif", type=Path, help="render the walkthrough to a GIF (needs Pillow)")
    p.add_argument("--font", help="path to a monospace font for the GIF")
    p.add_argument("--bold-font", help="path to a bold monospace font for the GIF")
    args = p.parse_args()
    scenes = build_scenes()
    if args.gif:
        render(scenes, args.gif, args.font, args.bold_font)
        return
    for scene in scenes:
        print(f"== {scene['title']} (offline demo) ==")
        for _, lines in scene["steps"]:
            for line in lines:
                print(plain(line))
        print()


if __name__ == "__main__":
    main()
