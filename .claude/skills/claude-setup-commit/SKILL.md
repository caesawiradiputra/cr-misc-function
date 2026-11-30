---
name: claude-setup-commit
description: Commit the AI assistant config of this repo (.claude/, CLAUDE/, .copilot/, .github/copilot-instructions.md) on the chore/claude-code-setup branch with the standard commit message. Use when adding or updating Claude Code or Copilot setup files here.
---

# Committing Claude Code setup

When adding or updating the AI assistant config in this repo, use branch
`chore/claude-code-setup` and the commit message below.

```text
🔧 chore(claude): add AI assistant config (Claude Code, Copilot)

- Add .claude/settings.json (permissions) and CLAUDE.md project guidance
- Add CLAUDE/ template (CLAUDE.md + slash commands)
- Add .copilot/ (skills, instructions, prompts) and .github/copilot-instructions.md
- Ignore .claude/settings.local.json (machine-specific permission overrides)
```

### What this setup provides

- **`.claude/settings.json`** — shared Claude Code config:
  - `permissions.deny` blocks reading/editing `.env`, `.env.dev`, `.env.prod`,
    `.env.production`, `token.json`, `*.key`, `*service-account*.json`, and editing/writing anything under `legacy/**` (rollback/
    reference snapshots — see AGENTS.md)
  - No hooks: the `ruff format` + `ruff check --fix` run after Claude edits or
    writes a `.py` file is a `PostToolUse` hook in the user's global
    `~/.claude/settings.json`; copy it from `CLAUDE/` when setting up a machine
- **`.claude/settings.local.json`** — this machine's permission allow-list
  (absolute paths); gitignored, never committed
- **`CLAUDE/`** — canonical source for this project's `CLAUDE.md` and custom
  slash commands (`CLAUDE/commands/`); synced to the user's global
  `~/.claude/commands` via `scripts/powershell/chat-Sync-ClaudeContext.ps1`
- **`.copilot/`** — GitHub Copilot skills, instructions, and prompts; synced
  to `~/.copilot/` via `chat-Sync-CopilotContext.ps1`
- **`.github/copilot-instructions.md`** / **`.github/domain-copilot-instructions.md`**
  — repo-wide and domain-specific Copilot instructions

This repo doubles as a **template/config source**: `.claude/`, `CLAUDE/`,
`.copilot/`, and `.github/` here are designed to be copy-pasted into other
projects as a starting point.
