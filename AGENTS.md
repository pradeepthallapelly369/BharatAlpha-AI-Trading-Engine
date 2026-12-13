# Antigravity Agent Guidelines

- Local AI Gateway: OmniRoute (`http://127.0.0.1:20128`)
- FastAPI Gateway: `claude_fastapi_gateway.py` (`http://localhost:8008`)
- Paired CLI: Claude Code CLI (`claude`) configured for Claude, GPT, and Grok models
- Model Catalog: [models.json](file:///home/upc/every_thing_claude/models.json) (520+ models across Claude, GPT, and Grok)
- ChatGPT Astra Tool: [ask_astra.py](file:///home/upc/every_thing_claude/ask_astra.py) & skill `astra`
- Cowork configuration: See [CLAUDE.md](file:///home/upc/every_thing_claude/CLAUDE.md) and [claude_fastapi_gateway.py](file:///home/upc/every_thing_claude/claude_fastapi_gateway.py)

## Antigravity & Gemini Autonomous Agent Directives
- **Outcome-Driven Execution**: Deliver verified end states rather than narrating steps.
- **Artifact-First for Complex Tasks**: Generate or update an Implementation Plan artifact before modifying multiple files or undertaking structural refactoring.
- **Precision File Tooling**: Base all edits on inspected files; strictly prefer surgical replacements over broad overwrites.
- **Verification Gates**: Always verify terminal execution, unit tests, and pre-flight checks (`./inspect --ci`) before declaring tasks complete.
- **Autonomy & Safety Gates**: Autonomously read files, make scoped edits, and run non-destructive tests. STOP and request confirmation before running destructive terminal commands (`rm`, dropping databases, `git reset --hard`, force pushes) or adding major external dependencies.
- **Prompt Master Engine**: Use skill `prompt-master` (`.agents/skills/prompt-master`) to refine complex prompts into structured, concise execution specs whenever asked.

## Centralized Architecture & Multi-Agent Orchestration
- **Tiered Skill Routing**: Load core invariants (`prompt-master`, `systematic-debugging`, `karpathy-guidelines`, `accidental-data-loss-prevention`, `using-superpowers`) on initialization; load domain specialist clusters (`BharatAlpha`, `GlobalCareer`, `Impeccable`, `REA`) on-demand to preserve context budget.
- **Git Worktree Isolation**: Autonomous feature sprints run in dedicated worktrees (`.claude/worktrees/*`) to eliminate git state collisions.
- **Inspection Readiness**: Keep workspace root pristine. All loose dashboards belong in `src/apps/*/dashboard/`, data in `powerbi_data/` or `data/` (git-ignored for runtime/PII), notes in `docs/notes/`, and historical backups in `archive/`. Credentials and personal contact values are strictly confined to `.env` (with `.env.example` as public contract).
