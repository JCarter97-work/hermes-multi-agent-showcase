# First 30 minutes after `setup.py`

1. `python scripts/doctor.py --offline --check-profiles`
2. Copy `templates/env.example` into each profile `.env` **locally**. Fill keys there. Never commit `.env`.
3. Open Hermes **Bot Mode**. The first chat with each bot creates that session. You do not copy chats from this repo.
4. Confirm the chain: send one short line to Wren. If Gemini is capped you should see a switch to Grok in the same turn (`api_max_retries: 1`).
5. One tiny prompt per agent (no live jobs, no spend):

| Agent | Test |
| --- | --- |
| Wren | `list my six profile ids` |
| Jobbsie | `do not send anything. what is your Grok pin?` |
| Bia | `research only: one sentence on what you refuse to do` |
| Ælfwyn | `do not run Blender. what JSON fields may you edit?` |
| Pip | `local only: say which model you use` |
| Comfy | `do not load weights. where should H3 files live?` |

Live `SOUL.md`, skills, memory, and personal notes stay on the machine. This repo never ships them.
