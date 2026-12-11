# Changelog — claude-context-trim: shrink always-loaded Claude Code context

**Ticket:** none (own-initiative change, keyed by slug)
**Branch:** chore/claude-code-setup

All notable changes for this change are documented here. Newest entry on top.

---

## [Unreleased] — 2026-11-30

**Type:** Chore

### 📝 Summary

A `/doctor` health check found that the global `CLAUDE.md` template was over the
large-file warning threshold. Three task-specific sections (Docker and network speed in
WSL, Docker image CI standard, release and scratch folders) now live in `CLAUDE/docs/`
and are replaced by one-line pointers, so they load only when needed. The project
`CLAUDE.md` loses the standard `uv` commands block, and the Claude Code setup commit
workflow becomes the `claude-setup-commit` skill.

### 📋 Changes Made

**Files Added**

- `CLAUDE/docs/docker-wsl.md`, `CLAUDE/docs/docker-image-ci.md`,
  `CLAUDE/docs/release-scratch-folders.md` — the moved sections, text unchanged
- `.claude/skills/claude-setup-commit/SKILL.md` — the commit workflow

**Files Modified**

- `CLAUDE/CLAUDE.md` — three sections replaced by pointers (about 14k characters fewer)
- `CLAUDE.md` — `uv` commands block removed; setup-commit section shortened to a pointer
- `README.md` — version line date

### 🧪 Testing

Documentation and config only. Section text was moved by script, not retyped. Not
checked: whether the sync scripts copy `CLAUDE/docs/` to `~/.claude/docs/`.
