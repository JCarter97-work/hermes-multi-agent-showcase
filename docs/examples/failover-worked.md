# Redacted: Gemini 429, Grok finished the turn

Pairs with `scripts/simulate_429.py` and `docs/demo-transcript.md`.

```text
turn:  Ælfwyn, JSON missing camera.name
gemini: HTTP 429  (free-tier daily cap)
agent.api_max_retries: 1
switch: xai-oauth grok-4.6
grok:   same transcript, prior tool JSON kept
result: camera.name = Cam_Wide, file written, operator not asked to retry
```
