# Why this template exists

This repository is a methodology template for a six-agent Hermes desk. It focuses on local-first resilience, Grok-as-reasoning-anchor, and routing fallbacks to keep complex agents online when APIs hit capacity.

# Contributing

This is a template, not a live desk dump.

1. Do not commit `.env`, `auth.json`, keys, or live `config.yaml`.
2. Run `make doctor` and `make test` (or `python scripts/doctor.py --offline` and `python -m pytest -v`) before a PR.
3. Keep the public agent list to Wren, Jobbsie, Bia, Ælfwyn, Pip, and Comfy.
4. Prefer small PRs: docs, scripts, or templates.

See `SECURITY.md`.

## Ideas welcome

Low-effort PRs that help:

- Clearer wording on the six existing role cards under `agents/` (do not add new agents; the public desk stays at six)
- More JSON schemas under `templates/schemas/`
- Local-model notes (Qwen context size, other llama.cpp ports)
- Extra redacted transcripts under `docs/examples/`
