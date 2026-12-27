# Architecture

Hermes **profiles** are isolated agents: own `SOUL.md`, `config.yaml`, skills, and memory. Bot Mode gives each one a Bot Chat and a `message_agent` tool so they can hand work off without sharing private 1:1 threads.

```
Operator
   |
   +-- Wren      setup, PC, wiring, short plans
   +-- Jobbsie   jobs and application log
   +-- Bia       housing / move research files only
   +-- Ælfwyn    Caerleon Chronicles Blender + episode JSON
   +-- Pip       local-only small file jobs
   +-- Comfy     local image and video (MiniMax H3)
```

```mermaid
flowchart LR
  Op[Operator]
  Op --> Wren
  Op --> Jobbsie
  Op --> Bia
  Op --> Aelfwyn
  Op --> Pip
  Op --> Comfy
  Wren -.->|setup / handoff| Jobbsie
  Bia -.->|research files only| Jobbsie
  Aelfwyn -.->|renders| Op
```

## Handoffs

- Wren does not take Jobbsie’s job queue unless asked.
- Bia **searches and writes files**. She does not email landlords or send applications. Jobbsie (or the operator) sends anything that leaves the machine.
- Ælfwyn runs **ready-made** Blender scripts. She does not invent a whole production stack in one shot.
- Pip never uses cloud models. If a job needs the internet, she stops.
- Sync and updates: via your personal communication channel
- Grok counterparts: each Hermes agent posts a short handover so its Grok sister-bot stays aligned

### Sister-Bot Alignment (Global State Sync)

To keep Grok’s high-reasoning engine aligned with each agent's execution state, every agent performs a sync handshake:

1. **Local Execution:** The agent (e.g. Jobbsie) completes a task on the local desk.
2. **Channel Relay:** The agent posts a structured summary to your personal communication channel.
3. **State Alignment:** The Grok sister-bot counterpart monitors this stream to update its internal context. When Grok is later triggered for JSON repair or planning, it already has the agent's latest execution state.

The pipe is operator-controlled (a local file, Discord, or whatever they already use). It is never committed to git. Optional. Only there so the Grok side stays in sync.

Redacted example: [`docs/examples/handoff-transcript.md`](examples/handoff-transcript.md). JSON repair: [`docs/examples/json-repair.md`](examples/json-repair.md). Handshake: [`docs/examples/sister-bot-handshake.md`](examples/sister-bot-handshake.md).

## Tooling (typical)

- File and terminal tools on Wren, Jobbsie, Bia, Ælfwyn
- Web + browser on research bots (Bia, Jobbsie)
- Pip: files only, local model
- Ælfwyn: Blender on the same PC, episode JSON in a project folder
- Comfy: ComfyUI on the same GPU, see `docs/local-video-h3.md`

## Fallback (see also docs/models-and-fallbacks.md)

Gemini (cheap daily) → **Grok (high-reasoning / tool chains)** → local Qwen 30B.

Hard jobs should **start** on Grok (Jobbsie 4.7, Ælfwyn repairs). Gemini 429 still fails over to Grok. See `docs/models-and-fallbacks.md` and `docs/guardrails.md`.

Auxiliary compression and session titles: Gemini Flash-Lite, then local Qwen.

## Secrets

Keys live in each profile `.env`. This repo never stores them. `config.yaml` holds provider **names** and model ids only.

## State on failover

Hermes keeps the **same session transcript** when the provider switches. Tool results already in the thread stay there. Grok (or Qwen) sees the prior tool JSON, not a blank chat. That is why `api_max_retries: 1` matters: fail over once, do not wipe the turn.

## Why this stack

See `docs/why-hermes.md`. Short version: named profiles plus `fallback_providers` beat a heavy graph for a local-first personal desk.

## What lives outside git

Live `SOUL.md`, skills, memory, and personal notes stay on the machine. The operator creates them locally. This repo ships role cards and templates only. Shape only: [`docs/examples/soul-snippet.md`](examples/soul-snippet.md).

- Full private `SOUL.md`
- `skills/`
- memory files
- `.env`
- `auth.json`
