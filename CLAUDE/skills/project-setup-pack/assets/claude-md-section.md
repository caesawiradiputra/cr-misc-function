# CLAUDE.md section

Paste the part below the line into the project's `CLAUDE.md`, with the
placeholders filled in. Keep `CLAUDE.md` short: the rules files hold the detail.

---

## How we work

Full rules: `{{RULES_DIR}}` (agents, usage pacing, review routine, code
conventions, git and releases, docs and memory, writing style). Read only the
file the task needs.

### Build agents

`.claude/agents/` holds one file per agent. `{{PLAN_MODEL}}` plans and reviews,
`{{BUILD_MODEL}}` builds, `{{TEST_MODEL}}` tests and builds the risky parts,
`{{OWNER}}` merges. The main session picks the route before any agent runs and
names it on the checklist (`Route: small fix`, `Mode: normal` or `Mode: lean`).

- One ticket file per PR: `{{PLANS_DIR}}YYYY-MM-DD-<topic>.md` (template
  `{{PLANS_DIR}}TEMPLATE.md`). Agents append their own dated section; never
  rewrite another's.
- Review routine "lighter reviews": one combined plan review; Blocker and High
  fixed in one batched pass, then a re-check of the fix diff only; Medium and
  Low as `sweep` in a later sweep PR. No finding is waved off.
- Every PR body has a **Who did what** line (agent and model per step,
  `skipped` for a step that did not run).
- The main session logs every agent run, merged PR and escape in
  `{{USAGE_LOG}}`; KPIs `{{KPI_EVERY}}`.

### Usage

Before a heavy job, ask `{{OWNER}}` for the window % and the weekly %. Keep
`{{DAY_RESERVE}}`% weekly free per working day left before `{{WEEKLY_RESET}}`.
When the limit is near, only save notes.

### Code

- Keys `domain__group__item`; env vars `{{ENV_PREFIX}}_<GROUP>__<NAME>`.
- `{{LANGUAGE_VERSION}}`, strict types, one docstring style; rules in plain
  functions, routes thin; files under `{{FILE_SIZE_SOFT}}` lines.
- Client differences are configuration with a default, never a fork.
- A new endpoint comes with its test and its screen. A bug fix adds a test.
- No real data, credentials or secrets in the repo.

### Git

- Work branches `{{WORK_PREFIXES}}` from `{{STAGING_BRANCH}}`; PR into
  `{{TEST_BRANCH}}` (merge commit) to test, then into `{{STAGING_BRANCH}}`
  (squash); `{{STAGING_BRANCH}}` into `{{PROD_BRANCH}}` (merge commit). Never
  amend or force-push `{{STAGING_BRANCH}}`.
- Conventional Commits plus gitmoji. Commit only when asked; stage named paths.
- A PR to `{{STAGING_BRANCH}}` is complete when it opens: `CHANGELOG.md` line
  under Unreleased, docs, `CLAUDE.md`. Push once when ready.
- Full local check: `{{CHECK_COMMAND}}`.

### Docs and replies

- Decisions go in `{{DECISIONS_FILE}}` with why and who chose.
- Status words: Built, At go-live, Later. Status docs stay true in the same PR.
- Reply to `{{OWNER}}` in Simplified Technical English. When a word differs
  from the agreed word list, ask "Do you mean X or Y?".
