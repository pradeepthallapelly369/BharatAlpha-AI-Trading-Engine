# Enterprise Workspace Governance & Inspection Makefile
.PHONY: help inspect test-ci report portal install-hooks clean-cache status

help:
	@echo "================================================================="
	@echo "      Enterprise Architecture & Inspection Control Menu          "
	@echo "================================================================="
	@echo "  make inspect        - Run full 6-gate technical pre-flight inspection"
	@echo "  make test-ci        - Run strict CI gate check"
	@echo "  make report         - Generate JSON inspection artifact"
	@echo "  make portal         - Display path and launch executive inspection portal"
	@echo "  make install-hooks  - Install local git pre-commit safety gate"
	@echo "  make clean-cache    - Remove stray pycache and temporary files"
	@echo "  make status         - Show git status and worktree summary"
	@echo "================================================================="

inspect:
	@python3 src/tools/inspect_workspace.py

test-ci:
	@python3 src/tools/inspect_workspace.py --ci

report:
	@python3 src/tools/inspect_workspace.py --report docs/inspection/inspection_result.json

portal:
	@echo "Executive Inspection Portal: docs/inspection/index.html"
	@python3 -m webbrowser docs/inspection/index.html 2>/dev/null || true

install-hooks:
	@git config core.hooksPath .githooks
	@echo "Git pre-commit hooks configured via .githooks/"

clean-cache:
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "Cleaned Python bytecode and cache files."

status:
	@git status --short
	@echo ""
	@git worktree list
