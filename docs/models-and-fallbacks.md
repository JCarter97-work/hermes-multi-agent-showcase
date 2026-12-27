# Models and fallbacks

Template shape is in `templates/config.yaml`.

## Main chain (chat)

| Order | Provider | Example model | Role |
| --- | --- | --- | --- |
| 1 | `gemini` | Flash family, **one model per bot** | Cheap daily work |
| 2 | `xai-oauth` | `grok-4.6` (Jobbsie may use `grok-4.7`) | **High-reasoning engine** and 429 failover |
| 3 | `llamacpp` | `Qwen3-Coder-30B-A3B-Instruct-Q4_K_M` at `http://127.0.0.1:18434/v1` | Offline last resort |

Spread Gemini model ids. Each Flash / Flash-Lite id has its own free-tier daily cap. If every bot uses the same id, they drain one bucket. Concrete ids: `docs/per-agent-models.md`.

## Task-based routing

| Kind of turn | Where it should run |
| --- | --- |
| Jobbsie multi-step tools | **Grok 4.7** (pinned) |
| Ælfwyn Blender / JSON repair | **Grok** |
| Wren non-trivial setup | **Grok** |
| Titles, compression, cheap chat | Gemini Flash-Lite |
| Pip | local Qwen only |
| Gemini 429 | switch to Grok now |

Suggested Gemini spread (adjust to ids your account lists):

| Bot | Gemini (example) |
| --- | --- |
| Wren | a stronger Flash |
| Ælfwyn | a stronger Flash (hard Blender/JSON work) |
| Jobbsie | a different Flash |
| Bia | Flash-Lite class |
| Pip | local Qwen first if you want her fully free; otherwise a Lite id |
| Comfy | a Lite id; Grok for graph repair |

## Auxiliary

- Compression: Gemini Flash-Lite → local Qwen
- Session titles: same
- `agent.api_max_retries: 1` and `auxiliary.transient_retries: 0` so a 429 / quota error **switches** instead of sitting on retries

## What not to put in git

- `GEMINI_API_KEY`
- llama.cpp API keys
- xAI OAuth tokens (`auth.json`)
- Any live `.env`

## Local Qwen 30B (Pip path)

`Qwen3-Coder-30B-A3B-Instruct-Q4_K_M` on llama.cpp at `127.0.0.1:18434`. On a 16GB RAM box expect roughly 5–15 tok/s, practical context 8k–16k, weak long tool chains. Free. Slow. Last line, or Pip always. Do not run it while Comfy is using the GPU.

## Cost note

Local-first for daily execution, Grok for reasoning anchors. On this desk that keeps most turns off frontier APIs. Treat the ~70% spend drop vs a pure-cloud setup as a rule of thumb, not a lab benchmark.
