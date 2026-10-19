# Archive — Old / Unused Items (Safety Backup)

> Created: 2026-10-20 by Claude Fable 5 (interview-cleanup pipeline)
> Policy: Items here are NOT deleted. They are kept for future review / recovery.
> Deletion allowed only if item has NOT been used/accessed in last 2 months (after 2026-08-20).

## Sections
- `old_dirs/` — directories with no recent access (before Aug 20 2026)
- `logs/` — log files (`*.log`, `.sqlite`, temp data)
- `dev_symlinks/` — broken or temporary symlinks (`fabric_pipeline_dev`)
- `dev_envs/` — python virtual environments (`venv_bt/`, `venvs/`)
- `build_artifacts/` — `__pycache__/`, `dist/`, `.egg-info/`
- `dev_temp/` — temporary scripts, scratch files

## How to restore
```
cp -r archive/old_dirs/<item> .
```

## Deletion policy (future)
Before removing any archive item permanently:
1. Confirm last access time > 60 days old
2. Confirm no active branch references it
3. Confirm no submodule dependency
