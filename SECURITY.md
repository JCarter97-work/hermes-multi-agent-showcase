# Security Policy

## Secrets Scanning
We use `scripts/doctor.py` to perform pre-commit secret scanning. It enforces:
- .env exclusion in .gitignore
- No committed API keys
- Automated secret-string pattern matching

## Responsible Disclosure
If you find a security issue or a secret leak in this repository, please reach out via GitHub issues or directly to the repository owner.
