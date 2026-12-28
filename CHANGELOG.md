# Changelog

## Unreleased

- CI: add `.github/workflows/ci.yml` (pytest, `doctor.py --offline`, offline 429 demo, setup dry run on Python 3.11 and 3.12)
- Examples: `episode_id` is now `ep-001` in the README, `docs/examples/json-repair.md`, and `docs/assets/sample-episode.json`, matching the schema pattern; new test validates them
- `scripts/setup.py`: per-agent configs, Pip strictly local-only, failed profile creation reported with a non-zero exit, same default Hermes home as `doctor.py`
- `scripts/simulate_429.py --demo`: offline 429 to mock fallback switch that checks the transcript is kept
- README: document how hard tasks start on Grok; link `docs/search-and-structured-outputs.md`
- `scripts/public_demo_map_board.py`: optional `--episode docs/assets/sample-episode.json`
- `docs/assets/sample-episode.json`: output path is `docs/assets/sample-board.png`, so running the demo does not overwrite the Lindisfarne still (generated board is gitignored)
- README: remove the TBD metrics table and the missing-GIF note, trim repeated sister-bot lines
- `docs/assets/sample-frame.png`: compressed from 2.36 MB to about 1.09 MB, same 1920x1080 size
- `SECURITY.md`: private vulnerability reporting, accurate `doctor.py` description
- `scripts/doctor.py`: scan `.github`, fail on invalid YAML, check `.gitignore`, stop printing env value lengths
- `CONTRIBUTING.md`: resolve the agent-count contradiction
- `docs/demo-transcript.md`: Bia's main model corrected to `gemini-2.5-flash`
- `agents/comfy.md`: add a general-audience content guardrail

- Doc polish: soul-snippet link, JSON-repair example, tighter builder note
- Architecture: add sync via personal channel and Grok sister-bot context alignment
- docs: add cost-optimization note to models-and-fallbacks
- README: reasoner vs router table, sister-bot sync log, secrets callout
- docs: explain sister-bot channel handshake
- README: Grok IDs, real JSON/failover examples, safety table, limitations

## 0.1.0

- Six agents: Wren, Jobbsie, Bia, Ælfwyn, Pip, Comfy
- Grok as high-reasoning engine plus 429 failover
- Caerleon Chronicles Blender pipeline and Lindisfarne 793 still
- `scripts/setup.py`, `scripts/doctor.py`, `scripts/simulate_429.py`
- JSON schemas for job rows and Blender scenes
- Guardrails, first-30-minutes walkthrough, per-agent Gemini spread
- Local MiniMax H3 notes (`docs/local-video-h3.md`)
