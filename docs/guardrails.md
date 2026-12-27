# Guardrails and loop prevention

Bot Mode lets agents DM each other. Without limits they can ping-pong and burn tokens.

## Hops

- Message **one** teammate unless the operator asked for a fan-out.
- `expects_reply=false` for FYI notes. Do not wait for a thank-you loop.
- If a teammate answers, the parent relays to the operator. Do not DM them again with the same ask.

## Permissions by agent

| Agent | Can leave the machine | Cloud models |
| --- | --- | --- |
| Wren | drafts only until a yes | Gemini / Grok / local |
| Jobbsie | email only after a clear yes | Gemini / **Grok 4.7 preferred for multi-step job work** / local |
| Bia | **research files only**, never contact anyone | Gemini / Grok / local |
| Ælfwyn | local Blender + JSON only | Gemini / **Grok for script/JSON repair** / local |
| Pip | files only | **local Qwen only** |
| Comfy | local ComfyUI only | Gemini / **Grok for graph repair** / local |

## Loop stops

- Bia never emails. That cuts a common research ↔ send loop.
- Pip refuses browser and cloud. That cuts a “just search it” loop.
- Wren does not steal Jobbsie’s queue.
- Max practical hop count: operator → specialist → Wren (setup) → stop.

## Rate-limit behaviour

`api_max_retries: 1` so a 429 switches to Grok instead of retrying Gemini until the turn dies.
