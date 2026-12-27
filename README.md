# Multi-agent Hermes on Grok showcase

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/JCarter97-work/hermes-multi-agent-showcase/actions/workflows/ci.yml/badge.svg)](https://github.com/JCarter97-work/hermes-multi-agent-showcase/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![stdlib](https://img.shields.io/badge/runtime-stdlib%20only-lightgrey.svg)](pyproject.toml)

A template of a **six-agent Hermes** desk. **Grok is the high-reasoning engine** for long tool chains. Gemini handles cheap daily work. Local Qwen 30B is the offline last line.

This is a template of a live install. Secrets, personal files, and out-of-scope agents are not in this repo. Live `SOUL.md`, skills, memory, and personal notes stay on the machine and are created locally by the operator.

**Why this matters:** most agents die on a 429. This desk keeps going. Hard jobs (planning, Blender JSON repair, multi-step job work) are routed to **Grok on purpose**, not only when Gemini fails. All updates sync through your personal communication channel to keep all agents (and their Grok sister-bot counterparts) aligned in real-time.

## Builder Note: Why Grok Anchor-Routing?

Running autonomous agents in production breaks down in two ways: cheap models hallucinate complex tool schemas, and single-provider setups stall when hitting daily rate limits (HTTP 429).

I built this six-agent desk to solve both problems without burning frontier tokens on routine tasks. *Grok acts as the deliberate reasoning anchor*—handling multi-step planning, strict JSON schema repair, and live 429 failovers with full context preservation. Gemini Flash handles routine daily tasks, and a local Qwen 30B model guarantees offline continuity.

Proof of work on this desk: Ælfwyn's **Caerleon Chronicles** Blender path. Grok repairs episode JSON against `templates/schemas/blender_scene.schema.json`. The Lindisfarne 793 still below is a real render from that kit, not a stock image.

```mermaid
flowchart TB
  User[Operator] --> Desk[Hermes Bot Mode]
  Desk --> Wren
  Desk --> Jobbsie
  Desk --> Bia
  Desk --> Aelfwyn[Aelfwyn]
  Desk --> Pip
  Desk --> Comfy
  Wren -.->|setup| Jobbsie
  Bia -.->|research files only| Jobbsie
  subgraph route [Inference]
    Grok[Grok 4.6 / 4.7]
    Gemini[Gemini Flash]
    Local[Local Qwen 30B]
    Hard[hard tool chains] --> Grok
    Cheap[cheap daily] --> Gemini
    Gemini -->|429 switch now| Grok
    Grok -->|cloud down| Local
    Pip --> Local
  end
```

Lindisfarne 793 still from the Caerleon Chronicles map kit (`docs/caerleon-blender-pipeline.md`):

![Lindisfarne 793 map still](docs/assets/sample-frame.png)

## The six agents (public desk roles)

| Agent | Profile id | Job |
| --- | --- | --- |
| Hermes Wren Calder | `wren` | Setup, PC fixes, profile and fallback wiring |
| Hermes Jobbsie | `jobbsie` | Job hunting. Pins **Grok 4.7** for multi-step work |
| Hermes Bia | `bia` | Housing and relocation **research only** (no contacting anyone) |
| Hermes Ælfwyn | `aelfwyn` | Blender workshop for Caerleon Chronicles. **Grok** for JSON/script repair |
| Pip | `pip` | Small file jobs on the **local** 30B model only |
| Hermes Comfy | `comfy` | Local image and video (MiniMax H3). Fictional, historical and mythical characters |

## Routing (not only failover)

| Work | Model |
| --- | --- |
| Multi-step tools, planning, Blender errors | **Grok 4.6 / 4.7** (`grok-4.6`, `grok-4.7`) |
| Cheap chat, titles, compression | Gemini Flash / Flash-Lite |
| Gemini 429 or quota | switch to Grok immediately |
| Cloud down, or Pip | local Qwen at `127.0.0.1:18434` |

Each bot still has a chain: Gemini (spread ids) → Grok via xAI OAuth → local Qwen. Retries stay at 1 so a 429 **switches**. See `docs/models-and-fallbacks.md`.

### Reasoner vs router

| | Gemini Flash / Lite | Grok 4.6 / 4.7 |
| --- | --- | --- |
| Job | Volume: chat, titles, compression | Reasoning: tools, schema repair, planning |
| When | Cheap daily, until quota | On purpose for hard turns, and after 429 |
| Context | Fresh each cheap turn | Same transcript kept across the switch |
| Cost | Low until the daily cap | Spend it where it earns |

## Grok in action: JSON Repair
Reviewers often ask how these agents handle messy tool outputs.

*Gemini-Flash often hallucinates field names in complex Blender JSON; Grok adheres to the schema.*

```text
# Input: Malformed JSON from Gemini
{ "episode_id": "demo-001", "bad_field": "oops" }

# Grok (via tool_call)
*Applying template schema...*
{
  "episode_id": "demo-001",
  "scene_id": "demo-map-board-wide",
  "camera": { "name": "Cam_Wide", "lens_mm": 35 },
  "output": { "format": "png", "relpath": "docs/assets/sample-frame.png" }
}
```

## Failover in action
*Agent: Wren. Scenario: Daily cap hit.*

```text
gemini: HTTP 429  (daily cap reached)
agent.api_max_retries: 1
switch: xai-oauth grok-4.7
grok:   [completed successfully, kept prior context]
```

## Sister-bot sync (channel handshake)

Each Hermes agent has a matching Grok sister-bot. They share a simple **state-sync pipe**: a personal channel the operator already uses (shared chat or a local file). Hermes posts a short status handover. The Grok sister-bot reads it so the next planning or JSON-repair turn is not starting cold.

Optional. Operator-controlled. Never committed to git.

```text
jobbsie  → channel: task=tracker-check status=ok stale_rows=1 send=no
grok-jobbsie: scratchpad updated. next Grok turn already has that row.
wren     → channel: wiring ok. no email.
grok-wren: aligned. wait for operator.
```

See `docs/architecture.md` (Sister-Bot Alignment) and `docs/examples/sister-bot-handshake.md`.

## What this repo contains

- `templates/config.yaml` — routing template (no keys)
- `templates/env.example` — empty env names only
- `scripts/setup.py` — create the six profiles
- `scripts/doctor.py` — YAML, env names, llama port, secret scan
- `agents/` — public role cards (no personal data)
- `docs/` — architecture, Caerleon Blender pipeline, guardrails, search/JSON, why Hermes, local H3 video, redacted failover log
- `templates/schemas/` — Grok structured outputs (jobs, Blender scenes)
- `scripts/simulate_429.py` — mock cheap-tier 429 without burning quota
- `SECURITY.md` · `CONTRIBUTING.md` · `CHANGELOG.md`

## What this repo does **not** contain

- `.env`, `auth.json`, API keys, tokens, OAuth dumps
- Live `config.yaml` from a real profile
- Any other Hermes bots
- Live Comfy graphs, real-person stills, or model weights
- Personal notes, calendars, addresses, IDs, chat logs

> [!IMPORTANT]
> Keys stay in each profile `.env`. `scripts/doctor.py` scans the tree for secret-like strings before you push. Never commit `auth.json` or live `config.yaml`. See `SECURITY.md`.

## Requirements (to run a similar desk)

- [Hermes Agent](https://github.com/NousResearch/hermes-agent)
- Optional: Google AI Studio key for Gemini
- Optional: xAI / Grok sign-in (`xai-oauth`)
- Optional: local llama.cpp serving Qwen3-Coder-30B
- Optional: Blender, for the Ælfwyn path only
- Optional: ComfyUI + MiniMax H3 on a local GPU (see `docs/local-video-h3.md`)

## Quick start

```bash
python scripts/doctor.py --offline
python scripts/setup.py --dry-run
python scripts/setup.py
```

Then copy `templates/env.example` to each profile `.env` **locally**. Never commit `.env`. Enable Hermes Bot Mode. The first chat with each bot creates that session.

See `docs/first-30-minutes.md` for one test prompt per agent, `docs/per-agent-models.md` for routing, and `docs/examples/soul-snippet.md` for the minimal `SOUL.md` template. Handoff example: `docs/examples/handoff-transcript.md`. A Gemini to Grok turn that finished: `docs/examples/failover-worked.md`.

Runtime scripts are **Python 3.10+ stdlib only**. `pytest` / PyYAML are for CI.

Mock a Gemini-style 429 (does not call Grok by itself):

```bash
python scripts/simulate_429.py --fail 1 --port 8765
```

## Credits

Built on [Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent). Grok via xAI. Local Qwen via llama.cpp.

## Licence

MIT. See `LICENSE`.
