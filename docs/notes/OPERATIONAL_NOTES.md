# Operational Engineering Notes & Standards

## 1. Outbound Communication & Link Hygiene
- **Transport & Reply Tracking**: Automated application scripts dispatch via configured SMTP transport (`SMTP_EMAIL` / `GMAIL_SMTP_USER` in `.env`) with `Reply-To` and `CC` set to `TARGET_EMAIL`.
- **Professional Portfolio Links**: Application footers consistently reference GitHub (`https://github.com/pradeepthallapelly369`), LinkedIn (`https://linkedin.com/in/pradeep-thallapelly-890b17312`), and portfolio (`https://pradeepthallapelly369.github.io`).
- **Credential & PII Isolation**: All API keys, SMTP app passwords, and personal phone numbers (`CANDIDATE_PHONE`) are loaded strictly from `.env` and never hardcoded in tracked source files.

## 2. Repository Hygiene Rules
- Keep repository root pristine: no loose `.html`, `.xlsx`, `.csv`, `.parquet`, `.bak`, or `.db` runtime artifacts.
- Keep documentation notes organized under `docs/notes/` and architecture audits under `docs/inspection/`.
- Always run `./inspect --ci` and unit tests before pushing to `main`.
