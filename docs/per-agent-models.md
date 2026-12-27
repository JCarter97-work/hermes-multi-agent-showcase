# Per-agent Gemini ids (do not share one free-tier bucket)

API model IDs as of Dec 2026: `grok-4.6`, `grok-4.7`. Template default in `templates/config.yaml` is `grok-4.6`. Jobbsie pins `grok-4.7`.

Each Gemini **model id** has its own daily cap. Give every bot a different `model.default`. Shared template `templates/config.yaml` is only a starting point (Wren-shaped). Copy it, then change the id.

| Profile | Gemini (main) | Grok (fallback 1) | Local (fallback 2) |
| --- | --- | --- | --- |
| `wren` | `gemini-3.8-flash` | keep current Grok (4.6) | Qwen 30B |
| `jobbsie` | `gemini-3-flash` | **pin `grok-4.7`** | Qwen 30B |
| `aelfwyn` | `gemini-3-pro-preview` | **pin `grok-4.6`** (JSON/script repair) | Qwen 30B |
| `bia` | `gemini-2.5-flash` | keep current Grok | Qwen 30B |
| `pip` | unused (Pip is local-only) | unused | Qwen 30B always |
| `comfy` | `gemini-2.5-flash-lite` | keep current Grok for graph repair | Qwen 30B |

Auxiliary titles and compression for everyone: `gemini-3.5-flash-lite`, then local Qwen.

## Pin Grok without breaking the chain

Keep Gemini as `model.provider` / `model.default`. Do **not** delete `fallback_providers`.

Change only the first fallback model id:

```yaml
fallback_providers:
  - provider: xai-oauth
    model: grok-4.7   # Jobbsie
    # model: grok-4.6 # Ælfwyn / others
```

If you set `model.default` to Grok instead, you skip the cheap Gemini bucket on purpose. That is valid for Jobbsie on a heavy day. Restore Gemini as default when you want the free tier first again.

## Rough quota (not a promise)

- Gemini Flash-Lite for titles/compression: cheap. Treat as nearly free until the daily cap.
- Gemini Flash / Pro: daily chat. Spread ids so six bots do not share one cap.
- Grok: used **on purpose** for long tool chains and after a 429. Not only a spare tyre.
- Local Qwen 30B: free, slower, weaker on long tools. Fine for Pip. Last line when cloud is down.
