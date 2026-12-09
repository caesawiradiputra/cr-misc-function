# Global Claude Instructions

## Environment: detect, don't assume

Moved to `~/.claude/docs/environment-shell.md`. Read it before running shell commands or writing hooks and scripts under `~/.claude`. Key rules: take `Platform`/`Shell` from the session's environment block (bash on Linux/WSL, PowerShell on native Windows), and WSL and Windows have different home directories.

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
  line near the top, `Version: x.y.z · Updated: YYYY-MM-DD`; update both when a
  branch is ready for a PR to `dev` and at every release or deploy. Details:
  `~/.claude/docs/docs-version-line.md` (read it at those moments).

---

## Git Branch Strategy

Moved to `~/.claude/docs/git-branch-strategy.md`. Read it before creating a branch, opening or merging a PR, or touching `dev`, `sit` or `master`. Key rules: work branches PR into `dev` as a squash merge, `dev` goes to `master` as a merge commit, and never amend and force-push `dev`.

---

## Execution Discipline

Moved to `~/.claude/docs/execution-discipline.md`. Read it before writing or overwriting files, verifying references, sweeping after a correction, adding imports, or saying something does not exist. Key rules: `Read` before `Write` to any path you did not just create, add an import in the same edit as its first use, and say "not checked" instead of "not seen".

## Data Lake / DataWorks Conventions

Moved to `~/.claude/docs/data-lake-conventions.md`. Read it before working on data-lake pipelines, DataWorks nodes, `dt` partitions or data fixes. Key rules: `dt` is plain `yyyymmdd`, and DataWorks nodes receive `${bizdate}` only.

---

## Claude Tooling

Moved to `~/.claude/docs/claude-tooling.md`. Read it before changing anything under `~/.claude`. Key rules: helper scripts must run on the system `python3` 3.9 and on 3.10+, and every `~/.claude` change is mirrored (uncommitted, placeholders for company values) into the matching `CLAUDE/` file of `cr-misc-function`.

---

## Session Hygiene

Moved to `~/.claude/docs/session-hygiene.md`. Read it at the end of a unit of work (commit,
PR, passed check) and when the topic changes. Key rules: one session per task, compact only
at a pause, and at those moments give one line with the definition of done for the user to
confirm before the session is closed.

---

## Release and Scratch Folders

Moved to `~/.claude/docs/release-scratch-folders.md`. Read it at ticket kickoff, before writing under `release/` or `scratch/`, and after a release.

---

## Markdown Style

Moved to `~/.claude/docs/markdown-style.md`. Read it before writing or editing Markdown or Confluence text. Key rules: follow markdownlint, give every code block a language, put object names in backticks, and append (never edit) a bug fix to an existing BAST.

## Comment Style

Moved to `~/.claude/docs/comment-style.md`. Read it before writing code comments. Key rule: prose comments get a doubled marker (`##`), disabled lines keep the single `#`.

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
