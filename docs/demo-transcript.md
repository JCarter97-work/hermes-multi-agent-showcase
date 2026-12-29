# Redacted failover transcript

Reconstructed from a real desk turn. No keys, no personal data, no other bots.

**Task:** tiny health check on a research profile (`bia`).

```
operator: say hi in one line
desk:    main = gemini-2.5-flash
gemini:  HTTP 429  (free-tier daily cap)
switch:  fallback_providers[0] = xai-oauth grok-4.6
grok:    "Hi. Ready when you are."
result:  task completed, context kept, operator did not retry
```

What reviewers should take from this:

1. The 429 was treated as **switch now**, not “retry Gemini three times”.
2. Grok finished a normal chat turn with tools still available on that profile.
3. Local Qwen was not needed this time. It is still third in the chain if Grok is down.

This is an operator log, not a lab benchmark.

## Relative cost (honest, not lab numbers)

| Tier | What we actually see |
| --- | --- |
| Gemini Flash | Cheap until the daily cap. Then 429. |
| Grok 4.6/4.7 | Completes the same tool turn after the 429. Better at keeping schema keys. |
| Local Qwen 30B | Slower, weaker on long tools, works offline. |

No fake tokens/sec table. When we have measured runs we will add them here.
