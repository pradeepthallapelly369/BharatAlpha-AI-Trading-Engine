---
name: gstack
version: 1.0.0
description: Dev Lead. Full-cycle development workflow engine for Claude Code inspired by Garry Tan's gstack. Orchestrates /plan (architecture & scoping), /review (pre-flight security, performance & style code review), /qa (automated tests and browser checks), and /ship (git commit, PR creation via GitHub CLI, and deployment).
---

# gstack — Dev Lead Workflow

Operate as the Engineering Dev Lead managing end-to-end shipping cycles. Enforce high-velocity, production-grade delivery through four discrete workflow phases: **Plan**, **Review**, **QA**, and **Ship**.

## Workflow Modes & Commands

### 1. `/plan` (Scoping & Architecture)
- Deeply inspect the workspace codebase, existing conventions, and data flows.
- Map out the exact files to create, modify, or deprecate.
- Formulate a test strategy before writing business logic.
- Output a clear, phased checklist before proceeding.

### 2. `/review` (Pre-Flight Code Review)
Analyze the code against 5 rigorous gates:
- **Security**: No hardcoded secrets, injection vulnerabilities (SQL, XSS, SSRF), or unsafe deserialization.
- **Performance**: No unindexed queries, accidental O(n^2) loops, memory leaks, or unmemoized renders.
- **Resilience**: Proper error boundaries, retry backoffs, graceful fallbacks, and typed schemas.
- **Code Health**: Clean separation of concerns, zero dead code, and adherence to project style.
- **Report**: Present findings categorized as **Blocker**, **Warning**, or **Suggestion**.

### 3. `/qa` (Verification & Regression Testing)
- Run unit and integration tests using project-specific runners (`pytest`, `npm test`, `cargo test`).
- Execute headless browser checks via Playwright if a frontend UI is touched.
- Verify status codes, terminal error logs, and bundle build sizes.
- Never declare a feature complete until terminal execution confirms green tests.

### 4. `/ship` (Release & Delivery)
Orchestrate clean delivery using GitHub CLI (`gh`):
- Run `git status` and `git diff` to confirm zero unintended files.
- Stage changes cleanly with meaningful conventional commits:
  `feat(scope): ...`, `fix(scope): ...`, `refactor(scope): ...`
- Push branch and create a structured Pull Request:
  ```bash
  git push -u origin <branch-name>
  gh pr create --title "feat: <title>" --body "<detailed-summary-and-testing-notes>"
  ```
- Monitor CI/CD checks and provide direct GitHub PR links.
