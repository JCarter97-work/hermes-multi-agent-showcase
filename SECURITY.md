# Security Policy

## Secret checks

`scripts/doctor.py` is a pre-push check you run locally. It:

- parses every `.yaml` / `.yml` file in the repo (including `.github/`) when PyYAML is installed, and exits non-zero on a parse error. Without PyYAML it only checks that `templates/config.yaml` has the `model:` and `fallback_providers:` keys
- checks that `.gitignore` lists `.env` and `auth.json`
- scans text files in the repo, including `.github/`, for common secret-like patterns (Google, OpenAI-style, xAI, and GitHub tokens) and exits non-zero on a hit
- reports whether `GEMINI_API_KEY` and `LLAMACPP_API_KEY` are set, without printing their values or lengths

It is a pattern scan, not a full secret scanner, and it is not installed as a git hook. Still review your diff before you push. Never commit `.env`, `auth.json`, or a live `config.yaml`.

## Reporting a vulnerability

Please do **not** open a public issue for a security problem or a leaked secret.

Use GitHub private vulnerability reporting instead: open the **Security** tab of this repository and choose **Report a vulnerability**, or go to
<https://github.com/JCarter97-work/hermes-multi-agent-showcase/security/advisories/new>.

Include the file path and a short description. Do not paste live keys; say where they are and rotate them.
