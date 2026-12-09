# CLAUDE.md

Version: 0.1.0 · Updated: 2026-12-09

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Location

The workspace root (`cr-misc-function\`) is **not** the git repo — the repo lives in the child folder of the same name (`cr-misc-function\cr-misc-function\`). Run all git commands from the child folder.

## Architecture

This is a **Python 3.11 data-engineering utility library** used in Kubernetes-based data pipelines at BFI. It connects to multiple databases and Alibaba Cloud services.

### Connection Layer (`app/connections/`)

Two parallel implementations exist — use the **strategy-based** one (`create_strategy(db_type)` in `app/connections/strategies/`), not the monolithic `connection.py`.

`connection.py` is the older monolithic `DBConnector` class — kept for reference but the strategies are the active implementation.

### Configuration (`app/configs/`)

- `config.py` — loads `.env` (or `/vault/secrets/.env` in Kubernetes), instantiates all schemas, exposes module-level variables. Import from here: `from app.configs.config import DATABASE_MSSQL, ODPS, LOGGING_CONFIG`

### Dev Scripts (`scripts/powershell/`, `scripts/bash/`)

Git workflow, template-sync, and environment-management scripts ship in two
parallel forms: `scripts/powershell/*.ps1` for native Windows sessions, and
`scripts/bash/*.sh` for sessions where Claude Code or the IDE actually runs
inside WSL2/Linux instead. Same script names, same flags, same behavior —
pick whichever matches the shell actually running the session (see the
global `~/.claude/CLAUDE.md` "Environment" section). See
`scripts/powershell/README.md` / `scripts/bash/README.md` for the full
script overview and risk levels.

### New Machine Setup

`docs/dev-machine-setup.md` is the end-to-end checklist for a fresh Windows or
WSL/Ubuntu device: Claude Code, the global config from `CLAUDE/`, and VS Code
or Antigravity. Keep it in sync when the `CLAUDE/` template, the sync scripts,
or the IDE templates change.

## Key Conventions

- **Placeholder**: MSSQL/MySQL/Hive use `?`; PostgreSQL/Trino use `%s` — `BaseRepository._placeholder()` handles this automatically
- **Config validation** is deferred to connection time, not import time — missing env vars don't fail at startup
- `ODPS` in `config.py` is an `ODPSConfig` (not `DatabaseConfig`), mapped separately from `database_config`; `create_strategy("odps")` maps its `project` to the strategy's `default_project`. `oss_config` routes OSS connector names to `OSSConfig` objects
- `hologres` maps to `PostgreSQLStrategy` (shares PostgreSQL wire protocol)
- Log format defaults to `json` for production (Grafana); set `LOG_FORMAT=text` for local development
- Python 3.11 union syntax (`X | Y`, `list[str]`) throughout — do not use `Optional` or `Union`

## Committing Claude Code Setup

Use the `claude-setup-commit` skill when adding or updating the AI assistant config (`.claude/`, `CLAUDE/`, `.copilot/`, `.github/copilot-instructions.md`). This repo doubles as a template/config source: those folders are designed to be copied into other projects. `.claude/settings.local.json` is gitignored and never committed.
