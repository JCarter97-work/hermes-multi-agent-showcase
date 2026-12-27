# Why Hermes Bot Mode (not a heavy orchestrator)

This desk is one Windows PC, six named profiles, and an operator in the loop. That is a poor fit for LangGraph or CrewAI graphs that want a single process, a central state machine, and a cloud-only runtime.

| Need | Hermes Bot Mode | Heavy graph (LangGraph / CrewAI style) |
| --- | --- | --- |
| Separate souls, skills, memory | native profiles | you build it |
| Desktop / terminal / Bot DMs | same agent core | extra adapters |
| Swap Gemini / Grok / local mid-desk | `fallback_providers` | custom router |
| Local-first (Pip, Blender) | files on this PC | usually a server |
| Operator yes before send | standing approvals in the soul | extra nodes |

Trade-off: you do not get a pretty graph UI. You get isolation and a fallback chain that already matches how the desk is used.
