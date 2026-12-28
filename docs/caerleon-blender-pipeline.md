# Caerleon Chronicles: Blender / video pipeline (Ælfwyn)

Public description of a **history-channel** production path. No episode scripts, no private notes, no account logins.

## Roles

- **Ælfwyn** (Hermes profile `aelfwyn`): local workshop helper. Runs ready-made Blender map-scene scripts. Edits episode JSON only. Short, plain replies. Thinking mode off.
- A separate writer/producer agent can exist on the same desk. This public repo only documents Ælfwyn’s workshop slice.

## Machine assumptions

- Windows PC with Blender installed
- Project folder for episode JSON and scene scripts (path is local, not in this repo)
- Hermes profile with file + terminal tools
- Same fallback chain as the other bots (Gemini → Grok → local Qwen)

## Loop (high level)

1. Operator (or writer agent) drops a **scene brief** and a **ready-made** Blender script / JSON.
2. Ælfwyn checks the JSON fields she is allowed to touch (shot list, map scene names, output path).
3. She runs the script in Blender (background or UI, depending on the shot).
4. She reports: ran / failed, output file path, what to fix. She does not rewrite the whole pipeline.
5. Operator reviews the render, then edit/upload stays human.

Broken vs repaired episode JSON: `docs/examples/json-repair.md`.

A Blender demo (no private kit) lives at `scripts/public_demo_map_board.py`. It writes `docs/assets/sample-board.png` and does not replace the Lindisfarne still.

To drive it from the public sample JSON (`docs/assets/sample-episode.json`), which sets the camera name, lens, and output path:

```bash
blender --background --python scripts/public_demo_map_board.py -- --episode docs/assets/sample-episode.json
```

## Guardrails worth copying

- Run **existing** scripts. Do not generate huge one-off Python inside Blender without a review.
- One scene at a time.
- Do not change the PC clock, do not log into upload accounts, do not spend money.
- Keep episode JSON in the project folder, not in Hermes `memories/` if it is bulky.

## Why Grok shows up here

Blender error traces and JSON repairs are exactly the kind of tool-using turn that should fall through to Grok when Gemini hits a free-tier cap, then to local Qwen if the network is down.
