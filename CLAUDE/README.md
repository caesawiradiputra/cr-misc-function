# CLAUDE/ — Global Claude Code Configuration

This folder contains global configuration for [Claude Code](https://claude.ai/code) — the equivalent of GitHub Copilot's `.copilot/` system, adapted for Claude's slash command model.

## Installation

> **Setting up a new machine?** Follow
> [docs/dev-machine-setup.md](../docs/dev-machine-setup.md). It installs
> *everything* here: settings, hooks, status line, skills, plugins, MCP.
> The commands below cover only `CLAUDE.md` + `commands/`, the two parts
> that change often and get re-synced.

Copy the contents to your global Claude config folder — use whichever
matches the shell actually running your Claude Code session (native Windows
vs. WSL2/Linux; see `CLAUDE.md`'s "Environment" section for how to tell).
`scripts/powershell/chat-Sync-ClaudeContext.ps1` / `scripts/bash/chat-sync-claude-context.sh`
automate exactly this and are the preferred way to keep the two in sync —
the manual commands below are the one-off/no-script fallback:

```powershell
# Windows/PowerShell
New-Item -ItemType Directory -Path "$env:USERPROFILE\.claude\commands" -Force
Copy-Item -Path ".\CLAUDE\CLAUDE.md" -Destination "$env:USERPROFILE\.claude\CLAUDE.md"
Copy-Item -Path ".\CLAUDE\commands\*" -Destination "$env:USERPROFILE\.claude\commands\" -Recurse
```

```bash
# Linux/WSL/bash
mkdir -p ~/.claude/commands
cp ./CLAUDE/CLAUDE.md ~/.claude/CLAUDE.md
cp -r ./CLAUDE/commands/. ~/.claude/commands/
```

After copying, the commands are available in **every project** on this machine.

---

## Folder Structure

```text
CLAUDE/
├── README.md                       ← This file
├── CLAUDE.md                       ← Global always-on instructions (shared — one file,
│                                       branches internally on Windows vs Linux/WSL, since
│                                       it's prose Claude reads, not something that has to
│                                       run as one shell or the other)
├── commands/                       ← Slash commands (shared — plain markdown, no OS-specific content)
│   ├── commit.md                   ← /commit
│   ├── clean-gone.md               ← /clean-gone
│   ├── pipeline.md                 ← /pipeline
│   ├── handover.md                 ← /handover
│   ├── generate-pr-message.md      ← /generate-pr-message
│   ├── refactor-python.md          ← /refactor-python
│   ├── refactor-repositories.md    ← /refactor-repositories
│   ├── validate-lint-config.md     ← /validate-lint-config
│   ├── create-readme.md            ← /create-readme
│   ├── create-confluence-docs.md   ← /create-confluence-docs
│   ├── generate-cde.md             ← /generate-cde
│   ├── update-cde.md               ← /update-cde
│   ├── generate-cde-spreadsheet.md ← /generate-cde-spreadsheet
│   ├── setup-workspace.md          ← /setup-workspace
│   └── <name>.md (x9)              ← "runs on Opus" wrappers that invoke a skill with
│                                       model: opus: /brainstorming, /writing-plans,
│                                       /systematic-debugging, /receiving-code-review,
│                                       /feature-dev-opus, /security-review-opus,
│                                       /spec-to-backlog, /formal-document-review,
│                                       /extract-session-preferences
├── skills/                         ← Global skills (shared — identical on both OSes)
├── statusline-command.sh           ← Shared — identical on both OSes
├── mcp-servers.json                ← Shared — just the mcpServers key, never the full .claude.json
├── windows/                        ← Only the parts that actually differ on native Windows
│   ├── settings.json                 (hooks call powershell.exe + the .ps1 scripts below)
│   └── hooks/                        (session-start-context.ps1, user-prompt-repo-focus.ps1, _repo-context-lib.ps1)
└── linux-wsl/                      ← Only the parts that actually differ on WSL2/Linux
    ├── settings.json                 (hooks call bash + the .sh scripts below)
    └── hooks/                        (session-start-context.sh, user-prompt-repo-focus.sh, _repo-context-lib.sh, prompt-coach-capture.sh)
```

Everything here is a **point-in-time reference for setting up (or restoring)
this global config on a device** — not something that gets auto-synced like
`CLAUDE.md`/`commands/` do. Re-copy from the live `~/.claude/` on either side
whenever you want an updated snapshot. `settings.json` and `hooks/` are
genuinely OS-specific (different hook commands, `.ps1` vs `.sh`
implementations of the same three scripts; the prompt coach hook is WSL/bash only); everything else (`skills/`,
`statusline-command.sh`, `mcpServers`) was identical on both OSes at capture
time, so it's kept as one shared copy instead of duplicated per OS.

**Windows paths are placeholders, not this machine's literal path.**
`windows/settings.json`'s hook file paths use `C:\Users\<WINDOWS_USERNAME>\...`
— replace `<WINDOWS_USERNAME>` with the actual Windows account name on
whatever device you're setting this up on; don't copy the placeholder
literally. (An earlier capture of this reference had the original machine's
real username baked into both `settings.json` and one skill file — sanitized
before committing, since a working reference for a *different* future device
shouldn't hardcode one specific machine's path.)

**Other placeholders (this repo is public).** Replace these when installing a
file into `~/.claude/`:

| Placeholder | Where | Replace with |
| --- | --- | --- |
| `<WINDOWS_USERNAME>` | `windows/settings.json`, `CLAUDE.md`, `skills/jira-ticket-kickoff`, `skills/jira-in-da-sync`, `skills/bruno-collection` | The Windows account name |
| `<ATLASSIAN_SITE>` | `skills/jira-ticket-kickoff`, `skills/bast-*` | The Atlassian site name (`<site>.atlassian.net`) |
| `<ATLASSIAN_CLOUD_ID>` | `skills/bast-*` | The site's cloud ID (from `getAccessibleAtlassianResources`) |
| `PROJ` (as in `PROJ-1234`) | `skills/jira-ticket-kickoff`, `skills/bast-*` | Your own Jira project key |
| `<BAST_TEMPLATE_PAGE_ID>` | `skills/bast-generator` | The Confluence page ID of your `BAST DATA` template copy |
| `<BAST_FOLDER_ID>` | `skills/bast-generator` | The Confluence folder ID of your `BAST` folder (new BAST pages are copied into it) |
| `<PERSONAL_SPACE_ID>`, `<PERSONAL_SPACE_KEY>`, `<LOGBOOK_FOLDER_ID>`, `<WEEKLY_PAGE_ID>`, `<ON_HOLD_PAGE_ID>`, `<ARCHIVE_PAGE_ID_FOR_THAT_YEAR>` | `skills/logbook/config.example.json` (copy to `~/.claude/logbook/config.json`) | Your Confluence personal space and the weekly/archive page ids |
| `<COMPANY>` | `skills/bast-generator/references/template-map.md` | The company name used in the BAST Scope checkbox |
| `<WSL_USERNAME>` | `linux-wsl/settings.json` (the `prompt-coach` allow rule) | The WSL account name, i.e. the home directory `/home/<WSL_USERNAME>` |

Only `CLAUDE.md` and `commands/` are synced automatically
(`chat-Sync-ClaudeContext`), and neither has a placeholder that code runs:
`generate-pr-message` resolves `{jira-site}` at run time. Skills are copied
by hand, so substitute the placeholders at that point. Ticket keys shown as
`PROJ-1234` and repo names such as "a data-pipeline repo" are illustrative
only and need no substitution.

`scripts/` is deliberately **not** placeholdered: those scripts actually run
their `C:\Users\...` paths, so a placeholder would break them.

Excluded from every file here: `.credentials.json`, OAuth account info,
`sessions/`/`session-env/`/`projects/` (conversation transcripts),
`telemetry/`, `history.jsonl`, caches, and everything else in
`~/.claude.json`/`~/.claude/` beyond the config surface listed above —
nothing here should ever include secrets or usage data. Also excluded from
`skills/`: three Windows-only `*-workspace` scratch directories
(`documentation_auditor-workspace`, `jira-ticket-kickoff-workspace`,
`migrate-to-uv-workspace`) that are skill-eval/benchmark output, not
actual skills; and `skills/synced/`, which is claude.ai's cache of skills
synced from the account (UUID-named buckets), not skills authored here.

Also excluded from both `settings.json` files: the live
`autoMode.environment` block and any extra `autoMode.soft_deny` rules. They
describe this user's own orgs, repo paths, branch rules, and data
sensitivity, and this repo is public. Claude Code reads `autoMode` only from
user (`~/.claude/settings.json`) or managed settings, never from a project's
`.claude/settings*.json`. So write it per machine, and keep it
workspace-wide: entries that describe a single repo mislead auto mode in
every other repo.

---

## How It Works

### `CLAUDE.md` — Always-On Instructions

Claude reads `~/.claude/CLAUDE.md` at the start of every session. This file contains:

- Environment detection: Windows/PowerShell vs. Linux/WSL2/bash — determined
  from the session's own reported `Platform`/`Shell`, not assumed
- `uv` package manager commands (identical on both platforms)
- Project standards (docstrings, naming, commit format)
- Execution-discipline rules accumulated from real incidents (state-before-write,
  sweeping stale claims after a correction, multi-root workspace focus, etc.)
- Markdown/comment style rules
- Index of available slash commands

No action needed — it applies automatically.

### `commands/` — Slash Commands

Each `.md` file in `~/.claude/commands/` becomes a `/slash-command`. Invoke by typing `/command-name` in the Claude Code prompt.

Some commands accept arguments: `/command-name <argument>`

---

## Available Commands

### Git & Commits

| Command | Description | Usage |
| --- | --- | --- |
| `/commit` | Generate Conventional Commit + gitmoji message, review/refine, and commit | `/commit`, `/commit amend`, `/commit <guidance>` |
| `/generate-pr-message` | Generate PR messages + release folder for a branch deployment | `/generate-pr-message 1.2.0 "requirement text"` |
| `/clean-gone` | Delete local branches whose remote was deleted ([gone]), incl. worktrees | `/clean-gone` |
| `/pipeline` | Board of open tickets by stage (Jira, git, logbook) with the next step and flags | `/pipeline` |
| `/handover` | Update the ticket handover inventory and propose the Jira handover comment | `/handover` |

### Code Quality

| Command | Description | Usage |
| --- | --- | --- |
| `/refactor-python` | Refactor Python code while preserving behavior | `/refactor-python app/services/order_service.py` |
| `/refactor-repositories` | Apply mandatory repository class structure | `/refactor-repositories repositories/mssql/order_repo.py` |
| `/validate-lint-config` | Validate and sync ruff.toml + mypy.ini | `/validate-lint-config update` |

### Documentation

| Command | Description | Usage |
| --- | --- | --- |
| `/create-readme` | Create or update README.md | `/create-readme` |
| `/create-confluence-docs` | Generate Confluence-ready doc hierarchy | `/create-confluence-docs obligor api` |

### Data Governance (CDE)

| Command | Description | Usage |
| --- | --- | --- |
| `/generate-cde` | Mode A: Build enterprise CDE registry from scratch | `/generate-cde` |
| `/update-cde` | Mode B: Incremental CDE registry updates | `/update-cde add payment settlement CDE` |
| `/generate-cde-spreadsheet` | Generate CDE TSV files (Registry + Lineage + Usage) | `/generate-cde-spreadsheet onboarding` |

### Workspace

| Command | Description | Usage |
| --- | --- | --- |
| `/setup-workspace` | Set up or audit the workspace's Claude Code config (settings, permissions, hooks, MCP, skills), split correctly between workspace and global `~/.claude`; also audits IDE extensions and interpreters | `/setup-workspace` |

### Runs on Opus

Thin wrappers (`model: opus`) that invoke a plugin or global skill on the
strongest model. The underlying skill does the work; the wrapper just pins
the model.

| Command | Invokes |
| --- | --- |
| `/brainstorming` | Explore intent, requirements and design before implementation |
| `/writing-plans` | Turn a spec into a multi-step implementation plan |
| `/systematic-debugging` | Root-cause a bug before proposing fixes |
| `/receiving-code-review` | Evaluate incoming review feedback before implementing it |
| `/feature-dev-opus` | Guided feature development with architecture focus |
| `/security-review-opus` | Security review of pending changes on the branch |
| `/spec-to-backlog` | Confluence spec → Jira Epics and tickets |
| `/formal-document-review` | Review a contract, policy, or SP/demand letter |
| `/extract-session-preferences` | Extract durable preferences from the current session |

---

## Skills

Global skills in `skills/` trigger on their own when a request matches their
description. You can also call them by name.

| Skill | What it does |
| --- | --- |
| `migrate-to-uv` | Migrate a Poetry/Conda project to uv end to end (backup, `uv add`, config, verify) |
| `upgrade-python-version` | Move a project to a newer Python (e.g. 3.8 → 3.11): minimal dependency bumps, syntax-only rewrites, structure check, upgrade guide |
| `jira-ticket-kickoff` | Start or resume work on a ticket: fetch the requirement, sync `dev`, create the branch + `release/<TICKET>/` folder |
| `jira-in-da-sync` | Daily intake sweep over the source boards (`IN`, plus other boards in any status): clone assigned tickets that have no `PROJ` link (old ones are only listed), keep a checkpoint per board so later runs skip checked tickets, then remind which `PROJ` tickets still sit in Backlog / To Do / Data Analysis. State lives in `~/.claude/state/jira-in-da-sync.json` |
| `handover` | Keep a per-ticket inventory of the platforms and objects a change touches (`release/<TICKET>/docs/HANDOVER.md`) and post it as one Jira comment after your OK; includes the `handover.py` helper |
| `bast-generator` | Create a BAST handover page in Confluence from a ticket and its release folder |
| `bast-learn` | Learn a repo's BAST conventions from its older pages |
| `graphify-setup` | Set up Graphify (code knowledge graph) safely in a repo or every child repo of an umbrella folder: `.graphifyignore` with secret patterns, `graphify-out/` in `.gitignore`, AST-only build with no LLM and no hooks, adds a marked "Code graph (Graphify)" section to the repo's `CLAUDE.md` so Claude uses it, optional cross-repo merge |
| `github-actions-templates` | Start any GitHub Actions workflow (Docker image to ACR, Airflow DAG sync) from the standard template in this repo instead of hand-writing one: picks the template and standard, fills the placeholders, tests with `gh workflow run`, reports drift when updating an existing workflow |
| `template-sync` | Check whether the current repo applies the standard templates (Docker image CI, Airflow DAG sync, ruff, mypy, VS Code, Python scaffold files and folder layout) at their latest version, from version markers in two template repos, and update stale ones while keeping the repo's own values; differences kept on purpose are recorded in `docs/standards-deviations.md` |
| `prompt-coach` | Coach your written English prompts: a `UserPromptSubmit` hook saves each prompt locally (secrets masked, nothing leaves the machine), Claude adds a short note after each reply (how it was understood, a clearer sentence, other possible readings) and a full review goes to `~/.claude/prompt-coach/YYYY-MM.md`; `/prompt-coach on\|off\|status\|show`. WSL/bash only; includes the `coach.py` helper. Off until you run `/prompt-coach on`. Design: `docs/superpowers/specs/2026-11-02-prompt-coach-design.md` |
| `bruno-collection` | Generate and maintain one Bruno API collection per repo from a FastAPI repo's code: a fixed and a random request per endpoint, `LOCAL`, `DEV` and `PROD` environments (secrets empty), an optional per-environment token workflow, an OKF `docs/` bundle, add-only `sync`, user-owned external requests that survive a reset, and a read-only `scan` for plain-text secrets that never prints a value. Random values look real where the schema gives an example (a `fake` library in the collection script: uuid, KTP, names, phone, dates), for a test service only. Includes the `bruno_collection.py` helper. Output goes to your Bruno folder (`/mnt/c/Users/<WINDOWS_USERNAME>/Documents/bruno/`) via `--out` or `BRUNO_COLLECTIONS_DIR`. Design: `docs/superpowers/specs/2026-11-02-bruno-collection-design.md` |
| `okf-writer` | Create, update or lint an Open Knowledge Format bundle (concept files with provenance, `index.md`, `log.md`); includes the `okf_lint.py` checker. See `docs/guidelines/OKF-OPEN-KNOWLEDGE-FORMAT.md` |
| `project-setup-pack` | Set up a project with the proven working practices, customized per project: build agents and model split (plan and review, build, test, lean mode), usage pacing and token saving, the "lighter reviews" routine and proof of done levels, code conventions (`domain__group__item` keys), branch flow, commits, changelog and versions, CI minutes, decisions with their reason, memory upkeep, Simplified Technical English. Placeholders plus a "customize per project" guide; agent, ticket and PR templates in `assets/` |
| `umbrella-review` | Run from an umbrella folder of child repos (or one repo): what the last work was per repo, branches never merged or tested (stalled, cancelled, forgotten), README and CLAUDE.md drift against releases and PRs to `dev` (the `Version:` line convention), pending items and a dated report; read-only, never fetches, never reads secrets or package folders (a Python collector enforces the allow-lists, tested with canaries in `tests/test_umbrella_review.py`) |
| `confluence-ops-docs` | Business/ops documentation for Confluence derived from a codebase |
| `documentation_auditor` | Audit docstrings and comments |
| `logging_auditor` | Audit logging strategy and log quality |
| `process-skill-auditor` | Audit how a skill or agent was used in a session |
| `extract-session-preferences-core` | Distill durable preferences from a session into memory / `CLAUDE.md`, keeping a cross-session evidence ledger in `~/.claude/preference-registry/` (CSV files plus the `registry.py` helper shipped with the skill; the data is personal and not part of this template; see the skill's `REGISTRY.md`). The `/extract-session-preferences` command runs it on Opus; the skill carries `-core` so its name doesn't clash with the command |
| `formal_document_reviewer` | Review formal documents (EN/ID) for unusual or high-impact terms |

---

## Command Arguments

Commands that accept `$ARGUMENTS` use whatever text you type after the command name:

```text
/refactor-python app/utils/data_utils.py
                 ^^^^^^^^^^^^^^^^^^^^^^^^ → $ARGUMENTS
```

```text
/validate-lint-config update
                      ^^^^^^ → $ARGUMENTS (action: validate/update/sync/check-only)
```

```text
/update-cde add CDE-PAY-006 for settlement method in payments context
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ → $ARGUMENTS
```

If no arguments are given, the command will ask for the required context.

---

## Copilot → Claude Mapping

This folder was created from `.copilot/` configuration. The mapping is:

| GitHub Copilot | Claude Code |
| --- | --- |
| `.github/copilot-instructions.md` | `~/.claude/CLAUDE.md` (global) or `CLAUDE.md` (project) |
| `.copilot/instructions/*.instructions.md` | Sections in `CLAUDE.md` |
| `.copilot/prompts/*.prompt.md` | `~/.claude/commands/*.md` |
| `.copilot/skills/*/SKILL.md` | `~/.claude/commands/*.md` |
| `.copilot/agents/*.agent.md` | `~/.claude/commands/*.md` |

---

## Per-Project Override

To override or extend global commands for a specific project, create a local `.claude/commands/` folder in the project root. Project-level commands take precedence over global ones with the same name.

```text
your-project/
├── .claude/
│   └── commands/
│       └── refactor-python.md   ← overrides global /refactor-python for this project
└── CLAUDE.md                    ← project-specific always-on instructions
```
