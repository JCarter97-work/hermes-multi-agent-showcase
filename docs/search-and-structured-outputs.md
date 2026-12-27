# Live search and structured outputs (Grok)

Grok is used where **fresh web/X context** or **strict JSON** matters. Gemini still does cheap titles.

## Jobbsie (jobs)

- Web search for roles and company news.
- X search when a hiring thread is the source.
- Output a row that matches `templates/schemas/job_tracker_row.schema.json` (no extra keys, no invented salary if the listing has none).

## Bia (housing research)

- Web search for public listings only.
- Writes files. Does not message agents.
- If Grok returns a listing blob, she copies URL + facts into the work folder. She does not “improve” a rent figure.

## Ælfwyn (Blender)

- Does not search the live web for the render itself.
- When a script fails, Grok repairs JSON against `templates/schemas/blender_scene.schema.json` so fields do not drift mid-turn (`episode_id`, `blender_script`, `output.relpath`).

## Why this is a Grok job

Long tool chains plus a schema are where a lightweight Flash model tends to stall or drop a required key. Pinning Grok 4.6/4.7 is the point, not a consolation prize.
