# Global Claude Instructions

## Environment: Windows/PowerShell OR Linux/WSL/bash — detect, don't assume

This machine hosts Claude Code sessions in **two different environments** depending on how the session was launched:

- **Native Windows** — PowerShell is the primary shell.
- **Linux/WSL2 (or another POSIX shell)** — bash is the primary shell. This happens whenever Claude Code, or the IDE's integrated terminal hosting it, is actually running inside WSL rather than directly on Windows.

**Determine which one you're in from the session's own reported environment, not from this file.** Every session's environment block reports the actual `Platform`, `Shell`, and `OS Version` (e.g. `Platform: linux`, `Shell: bash`, `Linux ...-microsoft-standard-WSL2` is WSL2/bash; `Platform: win32` with a PowerShell shell is native Windows). That signal is authoritative — this file only describes what to do once you know which case you're in, it does not mean you're always on native Windows. If a repo's own project-level config or scripts assume one shell only (e.g. a hook or script that hardcodes `powershell.exe`, or one that hardcodes `bash`), and the actual session is the other kind, use the counterpart instead of forcing the mismatched one — most of this repo's own tooling now ships both a `.ps1` and a matching `.sh` for exactly this reason (see `scripts/powershell/` + `scripts/bash/` in `cr-misc-function`).

**Global config under `~/.claude/` (hooks, statusline, scripts) must match whichever environment Claude Code and the IDE actually run in** — don't write or leave global hooks/scripts assuming Windows PowerShell if the sessions that use them actually run in WSL/bash, or vice versa. When in doubt, check what actually executed successfully in past sessions on this machine before assuming.

### Command Execution Rules

**If Windows/PowerShell primary:**

- **Primary**: PowerShell 5.1+ — use for all complex operations
- **Secondary**: cmd.exe — when PowerShell equivalent is unnecessarily complex
- **Never use**: Linux/bash commands (`ls -la`, `cat`, `grep`, `rm -rf`, `export`, etc.) unless bash is confirmed available (Git Bash, WSL interop) AND the actual shell in use for this session is bash

**If Linux/WSL2/bash primary:**

- **Primary**: bash/POSIX shell for everything
- PowerShell is only reachable if invoked explicitly (e.g. `powershell.exe` via WSL interop, when present) — never assume it's on PATH; check first (`command -v powershell.exe`)
- **Never use**: PowerShell/cmd.exe syntax in commands you actually execute in this session

### Command Reference

| Task | PowerShell (Windows) | bash (Linux/WSL) |
| --- | --- | --- |
| Navigate | `Set-Location "C:\path"` | `cd /path` |
| List files | `Get-ChildItem` | `ls -la` |
| Show file | `Get-Content file.txt` | `cat file.txt` |
| Search text | `Select-String -Path "*.py" -Pattern "x"` | `grep -rn "x" --include="*.py"` |
| Create dir | `New-Item -ItemType Directory -Path "a\b" -Force` | `mkdir -p a/b` |
| Delete dir | `Remove-Item -Path "folder" -Recurse -Force` | `rm -rf folder` |
| Set env var | `$env:VAR = "value"` | `export VAR=value` |
| Find command | `Get-Command python` | `command -v python` |

cmd.exe equivalents (Windows-only fallback, when PowerShell is unnecessarily complex): `cd`, `dir`, `type file.txt`, `findstr "x" file.txt`, `mkdir a\b`, `rmdir /s /q folder`, `set VAR=value`, `where python`.

### Chaining Commands

```powershell
# PowerShell: use semicolons
Set-Location C:\project; python --version; uv sync
```

```bash
# bash: use &&
cd /path/to/project && python --version && uv sync
```

### Virtual Environment

```powershell
# Activate (PowerShell)
& ".\.venv\Scripts\Activate.ps1"

# If blocked by execution policy:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
& ".\.venv\Scripts\Activate.ps1"
```

```bash
# Activate (bash)
source .venv/bin/activate
```

### Python & Package Management (uv)

Identical on both platforms — `uv` is cross-shell:

```shell
uv sync                     # Install / sync dependencies
uv add package_name         # Add package
uv add --dev package_name   # Add dev dependency
uv remove package_name      # Remove package
uv run python script.py     # Run with auto-activated venv
uv run mypy app/            # Type check
uv run ruff check .         # Lint
uv run ruff format .        # Format
uv run pytest tests/        # Run tests
```

### Path Handling

Use the path style native to the actual environment — don't force Windows backslashes inside a WSL/bash session or vice versa:

```powershell
# Windows/PowerShell
$path = "C:\Users\<WINDOWS_USERNAME>\Documents\Repo\project"
```

```bash
# Linux/WSL/bash
path="/home/<user>/repo/project"
```

A WSL2 session and its "same machine" Windows side are **different filesystems with different home directories** (`/home/<user>` under WSL vs `C:\Users\<user>` on Windows) — a global config path that's correct on one side (e.g. `~/.claude`) resolves to a completely different physical location on the other. Don't assume a path that worked in one environment applies in the other just because it's "the same machine".

### Git (same syntax on all platforms)

```shell
git status
git add .
git add -p
git diff --staged
git commit -m "message"
git log --oneline -10
git push origin branch_name
```

---

## Docker and Network Speed in WSL

Moved to `~/.claude/docs/docker-wsl.md`. Read it before running Docker, building images in WSL, or diagnosing slow downloads, `autoProxy`, `ERR_PROXY_TUNNEL` or Atlassian MCP 503 errors.

---

## Docker Image CI Standard (GitHub Actions)

Moved to `~/.claude/docs/docker-image-ci.md`. Read it before creating or changing a `.github/workflows/docker-image.yml`, image tags, or a Dockerfile base-image pin.

---

## Project Standards

- **Package manager**: uv (not pip directly). When a repository uses uv/pyproject.toml
  for local development alongside shared requirements files used by CI or Docker, manage
  local development dependencies through pyproject.toml/uv rather than modifying the
  shared requirements file solely to resolve local dependency conflicts.
- **Python style**: Google-style docstrings, PEP 8, snake_case functions/variables, PascalCase classes
- **Commit format**: Conventional Commits + gitmoji (see `/commit`). When
  committing, commit all of my own changes and split them into logical commits
  when they cover separate concerns.
- **Multi-repo sessions**: commit and push only in the session's focus repo.
  Leave edits made in other repos uncommitted, for those repos' own sessions to
  commit and push.
- **Commit and push only when I say, on the current branch by default.** Do not
  commit, push or open a PR unless I asked. When I ask, use the branch I am on
  and split the work into several commits that group and describe the different
  changes (feature, tests, docs, CI), instead of making a new branch. Create a
  new branch only when I say so, or when you strongly recommend it because the
  change is really different from the branch's purpose (for example it must ship
  separately); in that case ask first, with the reason, and wait. Never stage
  with `git add -A` or `git add .` when the tree holds my own uncommitted edits;
  add named paths only. (Added 2026-10-30, a pricelist repo: a CI
  change went to a new branch with no ticket key when I wanted to test on the
  work branch, and my uncommitted file was staged by mistake.)
- **Type hints**: Match project Python version — check `pyproject.toml` first
- **Docs version line**: `README.md` and `CLAUDE.md` of every repo carry one
  line near the top, `Version: x.y.z · Updated: YYYY-MM-DD`. When a branch is
  ready for a PR to `dev`, and at every release or deploy, update both files
  (at least the version and the date, even when nothing else changed), so their
  last edit stays close to the point the work counts as done. `x.y.z` is the
  repo's release version (the `pyproject.toml` version, or the image tag); a
  repo with no version starts at `0.1.0`. The `umbrella-review` skill flags a
  missing line, a version that differs from the manifest, and docs older than
  the last release. (Added 2026-11-13: finished work was handed over for
  testing and then forgotten, and the docs had not moved with it.)

---

## Git Branch Strategy

Moved to `~/.claude/docs/git-branch-strategy.md`. Read it before creating a branch, opening or merging a PR, or touching `dev`, `sit` or `master`. Key rules: work branches PR into `dev` as a squash merge, `dev` goes to `master` as a merge commit, and never amend and force-push `dev`.

---

## Execution Discipline

Rules learned from a real incident (PROJ-1772 session, 2026-08-03): a Write call
overwrote an untracked, tested SQL file with no recovery path, then a follow-up
verification pass "confirmed" the reconstruction against a reference that was
already known to be wrong.

- **Check state before writing.** Before `Write` to any path you didn't just
  create yourself this turn, `Read` it (or check `git status`/`git diff`)
  first — no exceptions. Untracked files have no safety net; overwriting one
  can be unrecoverable.
- **Establish materiality before chasing fidelity.** Before spending more than
  one tool call verifying a low-level detail (exact whitespace, formatting,
  byte-for-byte match), state explicitly whether it's functionally material.
  Don't burn tool calls reproducing something whose relevance was never
  established.
- **Check the cost before a large read.** Before reading a large source
  (session transcripts, a full Confluence page, a big Jira result), estimate
  its size and likely cost. Prefer efficient, authoritative sources: local
  files, git history, PRs, changelogs and targeted Jira queries. Use larger or
  more expensive sources when necessary; if the only viable route has
  significant cost, explain the trade-off and ask before proceeding. (Added
  2026-10-09, logbook session: the user asked not to scan a week of
  transcripts, then chose a local CSV as the source of truth over re-reading
  the Confluence page, both to save tokens.)
- **Trust but verify the reference itself.** When checking reconstructed or
  new content against an existing "reference" (another file, a prior commit,
  a doc), confirm that reference is actually authoritative before diffing
  against it — a convenient reference isn't automatically a correct one.
  This extends to cross-system technical references too: before treating
  another system's example as a transferable template, confirm it matches
  the target's underlying engine, dialect, storage model, and relevant
  mechanism — a reference can be correct for its own context and still be
  the wrong template for the target. (Broadened 2026-10-01, a negative-list
  repo PROJ-1829 session: a Trino-dialect DDL and an `MSCK REPAIR TABLE`
  partition-refresh pattern from another repo were each initially applied
  to a MaxCompute/ODPS external table before correction.)
- **Sweep after correcting a claim, identifier, or behavioral constant.**
  After fixing a factual claim, renaming an identifier, or changing a related
  implementation detail in one location, grep the relevant changeset for stale
  occurrences of the old claim, identifier, or pattern before calling the fix
  done — corrections made in one place tend to leave stale duplicates
  elsewhere. This applies equally to **behavioral constants and rules** —
  retry counts, timeouts, thresholds, intervals, limits, default values,
  retry/fallback policies: changing the value invalidates every comment,
  docstring, configuration description, and runbook line that describes the
  old one. Sweep for those as part of the same change, not as a follow-up.
  Run the same sweep before asking the user to review a spec, design or
  changelog: re-read it end to end and fix stale, resolved or contradicting
  statements (decided questions still listed as open, "pending" notes that are
  done) instead of leaving the user to find them. (Added 2026-10-02,
  a negative-list repo PROJ-1874: the user asked twice, "why the open items still
  open?" and "any stale section before i start reviewing?", and both times
  stale text was there.)
  (Broadened 2026-08-12, PROJ-1768 session: the same rename silently missed a
  historical variant node, a final-table column, and a retired-but-not-removed
  column — three separate misses in one session, none of them prose claims.
  Broadened again 2026-08-21, data-pipeline repo session: making a retry
  count Airflow-Variable-driven left `retries=5` / `~25 min` claims stale in
  four places — two Confluence docs, a docstring, and a comment — none caught
  by the written plan, all caught later by review.)
- **After fixing a bug, check the parallel code next to it.** A defect is often
  one instance of a pattern (a missing fallback, an inconsistent join key, a
  mismatched value repeated across sibling `CASE` branches, parallel joins or
  similarly structured lookups). Before calling the fix done, scan the code
  immediately adjacent to and parallel with what you changed for the same
  pattern. This is a deliberate local check, not a repository-wide search.
  Report siblings you found; fix them when they are the same defect, or ask
  when they differ. (Added 2026-10-14, a lakehouse repo bug session: only one
  arm of a `CASE` was fixed and the user asked why the identical arms were
  left alone.)
- **Add a new import in the same edit as its first usage — never as a
  separate, earlier edit.** If a lint-on-save hook (e.g. ruff) runs between
  edits, an import saved with no usage yet gets flagged unused and
  auto-removed before the follow-up edit that would have used it, so that
  next edit then fails with a module-not-found/undefined-name lint error.
  Combine the import line and the code referencing it into one `Edit`
  old_string/new_string pair (or one `Write`) so the file is never saved in
  a state where the import has no consumer yet. (Added 2026-08-27: this kept
  recurring — import added first, ruff auto-removed it as unused, next edit
  broke on the now-missing name.)
- **Match existing in-repo usage before assuming an external system's
  semantics.** When implementing against an external system, first check how
  the existing codebase successfully interacts with the same resource or
  operation, and follow that established pattern before inferring behavior
  from external API parameter names or assumptions. (Added 2026-08-21,
  data-pipeline repo session: a new readiness-check script addressed MaxCompute tables
  as `schema.table` because the SDK exposed a `schema=` parameter, while the
  pipeline's own SQL in the same repo had been addressing those identical
  tables as `project.table` all along. Three tables silently reported MISSING
  while holding data; the working reference was in the repo the whole time.)
- **Before concluding a git branch or ref doesn't exist, fetch first.** Local
  branch listings can be stale — `git branch -a` only shows what's already
  been fetched, not what actually exists on the remote. Run `git fetch --all
  --prune` (or at least `git fetch <remote>`) before declaring a branch
  absent or unavailable. (Added 2026-09-04, a lakehouse-platform repo
  session: told the user "there's no develop branch" after checking only
  local refs; `origin/develop` existed the whole time but had never been
  fetched in this clone.)
- **Stick to the established focus root in a multi-root workspace.** Every
  folder under `C:\Users\<WINDOWS_USERNAME>\Documents\Repo\` is a non-git umbrella
  containing the real git repos one level down (each with its own
  `.code-workspace`, and sometimes its own trimming `ruff.toml`/`CLAUDE.md`).
  A Claude Code session's cwd is pinned to the umbrella (`folders[0]`) for
  the whole session regardless of which file is open or `@`-mentioned. Once
  a conversation is clearly focused on one sub-repo — by an explicit
  `@<repo>/` mention or by several turns of edits/reads all under one path —
  keep using that repo directly for file lookups; don't fall back to
  searching sibling repos or the umbrella unless the user asks about a
  different repo or the file genuinely isn't found. (Added 2026-09-09,
  API repo session: user flagged me re-searching the wrong root mid-
  conversation after focus was already established. A global `SessionStart`
  hook and a `UserPromptSubmit` hook — `~/.claude/hooks/session-start-
  context.ps1` and `user-prompt-repo-focus.ps1` — reinforce this by
  reporting sibling repos at boot and re-resolving a specific one the first
  time it's `@`-mentioned each session.)
- **A WSL-remote Antigravity/VS Code Python extension error mentioning `pet` (`spawn .../python-env-tools/bin/pet ENOENT`)** means the installed `ms-python.python` build lacks its native locator binary. Read `~/.claude/docs/antigravity-pet-fix.md` before diagnosing it.

---

## Data Lake / DataWorks Conventions

Moved to `~/.claude/docs/data-lake-conventions.md`. Read it before working on data-lake pipelines, DataWorks nodes, `dt` partitions or data fixes. Key rules: `dt` is plain `yyyymmdd`, and DataWorks nodes receive `${bizdate}` only.

---

## Claude Tooling

- **Helper scripts under `~/.claude` must run on the WSL system `python3` (3.9)
  and on 3.10+.** Avoid 3.10-only syntax (`X | None` in runtime-evaluated
  positions, `zip(strict=...)`, `match`) or add `from __future__ import
  annotations`, and verify on both (`uv run --python 3.9 python ...` and
  `--python 3.12`) before calling a change done. This is for personal tooling;
  project code follows that project's own `pyproject.toml`. (Added 2026-10-14,
  logbook helper: it failed on `str | None` under the system 3.9.)
- **Mirror `~/.claude` changes into the `cr-misc-function` template.** When a
  skill, command or `CLAUDE.md` under `~/.claude` is changed, make the same
  change in the matching `CLAUDE/` file of `cr-misc-function` on the same
  branch, replacing company-specific values with the placeholders listed in
  `CLAUDE/README.md` (the repo is public). Leave it uncommitted unless asked.
  If the template has already drifted from the live file, fix that too in the
  same pass instead of only reporting it. Logbook data and real config values
  never go into the repo. (Added 2026-10-14, seen in two repos: the user asked
  to mirror a skill change and to update the template in the same branch.)

---

## Release and Scratch Folders

Moved to `~/.claude/docs/release-scratch-folders.md`. Read it at ticket kickoff, before writing under `release/` or `scratch/`, and after a release.

---

## Markdown Style

Rules VS Code cannot auto-fix — apply these manually when writing or editing Markdown files:

- **Follow markdownlint formatting when writing Markdown.** Blank lines around headings and lists, no bare URLs (link them, e.g. `[TICKET-1](https://<jira-host>/browse/TICKET-1)`), plus the rules below.
- **Code blocks must always specify a language.** Use ` ```text ` for plain text or output; never leave the opening fence bare (` ``` `).
- **Table separators must have spaces around dashes.** Use `| --- | --- |`, not `|---|---|`.
- **Mermaid diagrams: use `<br/>` for line breaks, not `\n`.** `\n` inside a node or edge label renders as a literal backslash-n in some previewers (confirmed in VS Code's markdown preview) — use `<br/>` instead.
- **Object names and code-related text go in backticks.** Tables, columns, schemas, hosts, databases, workspaces, node and workflow names, paths, file names, cron expressions, commands and SQL keywords are written as inline code, in chat replies and in documents. In Confluence HTML use `<code>…</code>`. Plain words, labels and ticket keys stay plain text. (Added 2026-10-09, a BAST session: the user asked for it, then confirmed the result.)
- **Bahasa BAST and Confluence docs keep technical terms in English.** Translate only the connecting prose and instructions; words such as upload, folder, file, row, key, partition, delimiter, match, reject, delete, apply, promote, notice, alert, warning, mention, Variable, Connection, state, retry, re-run, cumulative list and un-release stay English. SQL and code comments are English. (Added 2026-10-14, a whitelist ops page: the first draft translated everything and the user asked for English technical terms.)
- **A bug fix on an existing BAST is appended, never edited in place.** Leave the old description, DDCL rows and Scenario Test rows exactly as they are. Add a divider row (or divider line in the description cell) labelled `BugFixing YYYYMMDD`, then the new description paragraph, DDCL rows and Scenario Test rows below it. The fix script goes in `release/<TICKET>/ddl/`, not in the prod-state folder, until the ticket is deployed. (Added 2026-11-30, DA-1885: I rewrote the original BAST rows for an `AND` to `OR` view fix and the user asked, "where the change in BAST? ... should not change the old BAST but append new line and row with label divider `BugFixing YYYYMMDD`".)

---

## Comment Style

- **Differentiate prose comments from commented-out/disabled lines.** When an
  explanatory/documentation comment sits directly above a disabled variable, config
  entry, or code statement, give the prose comment a doubled marker (`##`, or the
  language's equivalent doubled marker) and leave the disabled line itself on the
  single marker (`#`). The disabled line stays a one-character "delete the `#` to
  enable" toggle; the doubled marker signals "this is explanation, not something to
  uncomment." Example (`.env`):

  ```text
  ## Optional: only takes effect if the directory exists at startup.
  # SECRETS_DIR=/run/secrets
  ```

  Applies across all `#`-comment languages and formats: Python, PowerShell, `.env`,
  YAML, shell scripts, TOML.

---

## Work Logbook (weekly reporting)

Moved to `~/.claude/docs/work-logbook.md`. Read it when a task finishes, a PR is opened or merged, or the user mentions the logbook or the weekly report. Use the `logbook` skill and its helper, never hand-edit the CSV, and propose a row before writing it.

---

## Jira Status on PRs

When a PR is prepared or opened, check the ticket's Jira status (Atlassian MCP):
PR to `dev` → `Testing`; the PR merged into `dev` (user approval) → `Ready For Release`;
a PR to `master` changes nothing (CAB approval moves the ticket to `Deployment` and the
deployment to `PAT`; the user moves those). Notify and ask before
transitioning (never silently), pick the transition by its target status, and skip
when the ticket is already at or past it. Details: the "Jira Status Check" phase of
`/generate-pr-message`. If a repo's workflow lacks these statuses, report the
available transitions instead of guessing.

---

## Ticket Handover

If the main person on a ticket is away, whoever takes over must see where the change lives.
The `handover` skill keeps an inventory of the platforms and objects a ticket touches in two
files: `release/<TICKET>/docs/HANDOVER.md` (committed) and `scratch/<TICKET>/handover.state.json`
(ignored, posting bookkeeping). Recording is silent: when a plan names an object, when an artifact
for it is written or edited, or when the user reports applying a change. Posting is proposed at
`/commit` (after the commit), `/generate-pr-message` (both PRs) and `/handover`, only when the
inventory changed, as one Jira comment edited in place after the user's OK. A merge is not a
trigger and the Jira description is never edited. Secrets are never recorded.

---

## Available Slash Commands

| Command | Description |
| --- | --- |
| `/commit` | Generate Conventional Commit + gitmoji message, review/refine, and commit |
| `/generate-pr-message` | Generate PR messages + release folder for a branch deployment |
| `/logbook` | Add/update a weekly-report logbook row, print the weekly summary, copy the CSV to Windows |
| `/clean-gone` | Delete local branches whose remote was deleted ([gone]), incl. worktrees |
| `/pipeline` | Board of open tickets by stage (Jira, git, logbook) with the next step and flags |
| `/handover` | Update the ticket handover inventory and propose the Jira handover comment |
| `/refactor-python` | Refactor Python code while preserving behavior |
| `/refactor-repositories` | Refactor repository classes to mandatory structure |
| `/validate-lint-config` | Validate and sync ruff.toml + mypy.ini with environment |
| `/create-readme` | Create or update README.md following project standards |
| `/create-confluence-docs` | Generate Confluence-ready documentation hierarchy |
| `/generate-cde` | Mode A: Build enterprise CDE registry from scratch |
| `/update-cde` | Mode B: Incremental CDE registry enhancement |
| `/generate-cde-spreadsheet` | Generate CDE spreadsheet (Master Registry + Lineage + Usage) |
| `/setup-workspace` | Set up or audit the workspace's Claude Code config (workspace vs global split) |
| `/brainstorming`, `/writing-plans`, `/systematic-debugging`, `/receiving-code-review`, `/feature-dev-opus`, `/security-review-opus`, `/spec-to-backlog`, `/formal-document-review`, `/extract-session-preferences` | Wrappers that run the matching skill on Opus |
