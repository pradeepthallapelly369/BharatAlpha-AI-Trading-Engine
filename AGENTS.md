# Antigravity Agent Guidelines

- Local AI Gateway: OmniRoute (`http://127.0.0.1:20128`)
- FastAPI Gateway: `claude_fastapi_gateway.py` (`http://localhost:8008`)
- Paired CLI: Claude Code CLI (`claude`) configured for Claude, GPT, and Grok models
- Model Catalog: [models.json](file:///home/upc/every_thing_claude/models.json) (201 Claude, 297 GPT, 30 Grok models)
- ChatGPT Astra Tool: [ask_astra.py](file:///home/upc/every_thing_claude/ask_astra.py) & skill `chatgpt-astra`
- Cowork configuration: See [CLAUDE.md](file:///home/upc/every_thing_claude/CLAUDE.md) and [claude_fastapi_gateway.py](file:///home/upc/every_thing_claude/claude_fastapi_gateway.py)

## Matrimony Outreach Engine Rules (Shaadi.com & WhatsApp)
- **STRICT NO "NAMASTE" / "NAMASTHE" RULE**: NEVER use "Namaste" or "Namasthe" in ANY message under ANY circumstances.
  - For Parents / Family: Always use `"Hello Uncle & Aunty,"`
  - For Candidates (Self): Always use `"Hi [First_Name],"`
  - For Siblings: Always use `"Hello, I came across your sister [First_Name]'s profile..."`
  - For WhatsApp: Always use `"Hello!"` or `"Hello Uncle & Aunty!"`
- **STRICT SC/ST EXCLUSION GATE**: Any candidate matching SC/ST keywords must be automatically excluded, except for explicitly whitelisted IDs (e.g. Akshara Sarapu `DSHr9888940`).

## Antigravity & Gemini Autonomous Agent Directives
- **Outcome-Driven Execution**: Deliver verified end states rather than narrating steps.
- **Artifact-First for Complex Tasks**: Generate or update an Implementation Plan artifact before modifying multiple files or undertaking structural refactoring.
- **Precision File Tooling**: Base all edits on inspected files; strictly prefer surgical replacements over broad overwrites.
- **Verification Gates**: Always verify terminal execution and browser UI responsiveness before declaring tasks complete.
- **Autonomy & Safety Gates**: Autonomously read files, make scoped edits, and run non-destructive tests. STOP and request confirmation before running destructive terminal commands (rm, dropping databases, git reset --hard, force pushes) or adding major external dependencies.
- **Prompt Master Engine**: Use skill prompt-master (.agents/skills/prompt-master) to refine user requests into zero-token-waste, production-ready prompts whenever asked.

## Centralized Architecture & Multi-Agent Orchestration
- **Tiered Skill Routing**: Load core invariants (prompt-master, systematic-debugging, karpathy-guidelines, accidental-data-loss-prevention, using-superpowers) on initialization; load domain specialist clusters (Shaadi, GlobalCareer, Impeccable, REA) on-demand to preserve context budget.
- **Git Worktree Isolation**: Autonomous feature sprints run in dedicated worktrees (.claude/worktrees/* or /home/upc/*-worktree) to eliminate git state collisions.
- **Inspection Readiness**: Keep workspace root pristine. All loose dashboards belong in src/apps/*/dashboard/, data in lakehouse/ or data/, and historical backups in archive/. Credentials strictly confined to .env (with .env.example as public contract).
