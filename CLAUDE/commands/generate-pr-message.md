---
description: Generate staging + production PR messages and the per-ticket release changelog for the dev/master deployment flow
argument-hint: "[version] [\"optional requirement text\"]"
allowed-tools: Bash(git fetch:*), Bash(git branch:*), Bash(git diff:*), Bash(git log:*)
---

# Generate PR Message

Generate the pull request messages and release documentation for promoting a **feature/fix branch** through the deployment flow:

```text
feature/fix branch  ──PR──▶  dev (Staging / pre-prod)  ──PR──▶  master (Production)
```

**Branch roles:**

- `sit` — the SIT/UAT environment. **Intentionally out of scope:** merges to `sit` are frequent and often trivial (rename a function, tweak a test), so they don't warrant an AI-generated PR message or changelog. Write those by hand.
- `dev` — **staging / pre-production**, the gate before production. This command targets `dev`.
- `master` — production.

Run this command **when the branch is ready to merge into `dev`**. It always produces **both** PR messages at once:

1. **Feature/Fix → Dev** — full message for the staging PR (used now).
2. **Dev → Master** — short message for the production PR (reused later when `dev` is promoted to `master`).

It also creates or updates a single per-ticket changelog at `release/<TICKET-ID>/CHANGELOG.md`. **Every PR is a deployment** — the changelog is always created/updated for traceability.

## Usage

```text
/generate-pr-message [version] ["optional requirement text"]
```

**Parameters (both optional, order-independent):**

- `[version]` — semantic version **without a `v` prefix**, e.g. `1.2.0` (digits + dots).
  - Omit → the changelog entry is recorded under `[Unreleased]` until a version is assigned.
  - Provide when deploying app code that increments a version; omit for DB/config/infra-only changes.
- `["requirement text"]` — JIRA context in any language (quoted). Used **only** to understand intent. **Never copied** into any output. The ticket ID always comes from the branch name, not this text.

**Examples:** `/generate-pr-message 1.2.0` (versioned entry), `/generate-pr-message` (`[Unreleased]` entry); both always produce both PR messages.

---

## ⚠️ Critical Rules

1. **Git diff is the only source of truth.** If it is not in `git diff origin/dev...HEAD`, it does not exist in this PR. Never assume, infer, or invent files, methods, tests, or objectives.
2. **Never copy requirement text** into the CHANGELOG or PR — whether it comes from the `["requirement text"]` parameter or a requirement doc/PDF in the ticket folder. Use it for context only; reference the ticket instead (`Refs PROJ-XXXX`).
3. **No Business Requirements section** — all requirements live in JIRA.
4. **Description only if the user provided one.** If they did not, do not generate or assume one.
5. **Testing section only if** test files appear in the diff OR the user explicitly asks. Describe only tests actually present.
6. **Version never carries a `v` prefix** — use `1.2.0`, not `v1.2.0`, everywhere (changelog, PR messages, tags).
7. **Agent creates files only.** Do **not** run `git add`/`commit`/`push`/`tag` — the user does that after review.
8. **Release folder keeps only what changes.** When a release folder starts from a previous ticket's artifacts, keep only files whose content differs for this ticket: diff each against its source, delete empty-diff copies, and name the baseline ticket in the CHANGELOG. Files new to the ticket (docs, the requirement PDF) stay.
9. **Continue the ticket's own release.** A change to files that already belong to a ticket's `release/<TICKET-ID>/` folder (for example revising its DDL before it was ever deployed) is a new version entry in that ticket's existing `CHANGELOG.md`, not a new standalone `release/<slug>/` folder. Infer the ticket from the files being changed when the request does not name it.

---

## Workflow

> If the workspace root is not the git repo (nested repo folder), locate the folder containing `.git` and run all git commands from there. Project CLAUDE.md files document this where it applies.

### Phase 1: Detect Context

```powershell
git fetch origin
git branch --show-current
```

- **Extract ticket ID** from branch name — `fea/PROJ-1079-feature-name` → `PROJ-1079`. The branch is authoritative.
- **Identify type** from branch prefix: `fea/` → Feature, `fix/` → Fix, `refactor/` → Refactor, `perf/` → Perf.
- **Resolve version:** provided `X.Y.Z` as-is (strip any leading `v`), else use `Unreleased`.

### Phase 2: Analyze Changes (BEFORE writing anything)

The staging PR diff is the basis for both messages — the feature's changes are what will flow `dev → master`.

```powershell
git diff origin/dev...HEAD --name-status   # files changed
git log  origin/dev..HEAD --oneline         # commit history
git diff origin/dev...HEAD                  # actual code changes
```

If the repo has `graphify-out/graph.json` (the `graphify-setup` skill built it), refresh it first with `env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY graphify update .` (AST only, a few seconds, no LLM), then run `graphify explain "<name>"` on the shared classes or functions the diff touches to see what else depends on them. Mention any caller outside the diff in Code Review Notes. Skip when there is no graph, and never run `graphify install`, `hook install`, `extract` or `add`.

Categorize changes by file and functionality **based only on actual diff content**. Note breaking changes and dependencies only if visible in the diff.

**Two sources feed every output:** (1) the git diff above, and (2) the files you placed in the ticket folder (DDL, scripts, config, requirement PDFs — inventoried in Step 3a). Code descriptions come from the diff; deployment artifacts and intent come from the folder. Reflect both in the changelog and reference them in the PR messages.

### Phase 3: Create / Update the Per-Ticket Changelog

The changelog lives at a stable, **date-free, per-ticket** path so every run for the same ticket lands in the same file:

```text
release/<TICKET-ID>/
├── CHANGELOG.md   # one file per ticket, multiple version entries appended over time
├── ddl/           # database schema changes
├── data/          # data migration scripts
├── config/        # configuration changes
└── docs/          # implementation details
```

Example: `release/PROJ-1079/CHANGELOG.md`

#### Step 3a — Inventory & read the ticket folder FIRST

Before writing anything to the changelog, **scan `release/<TICKET-ID>/` for files the user added** and read them — they are first-class context alongside the git diff:

List the files under `release/<TICKET-ID>/` recursively (not only the four subfolders) and read the relevant ones:

- **`ddl/`** — read each `.sql` file; reference DDL changes in the **Changes Made** and call out schema/migration impact under **Breaking Changes**.
- **`data/`** — read migration/seed scripts; note data backfills or one-off scripts reviewers must run.
- **`config/`** — read config changes; note new/changed settings.
- **`docs/`** — read implementation notes, design docs, and **requirement PDFs** (use the Read tool's `pages` parameter for PDFs — up to 20 pages per call). Use these the same way as the `["requirement text"]` parameter: **for context only**, to understand intent. **Do not copy** requirement text into the changelog; describe the actual code/DDL/script changes instead.

List every file found under these subfolders in the changelog's **Release Artifacts** section so the deployment package is self-documenting. If a folder is empty, omit it.

**Check whether `release/<TICKET-ID>/CHANGELOG.md` already exists:**

- **Does not exist** → create `ddl/`, `data/`, `config/` and `docs/` under it and a new CHANGELOG with one version entry (see template).


- **Already exists** → read it, then **append or update**, never overwrite the whole file:
  - If a section for the **same version** (or `[Unreleased]`) exists → update that section in place with the latest diff analysis.
  - If this is a **new version** → insert a new version section at the **top** of the entries (newest first), keeping all prior entries intact.
  - Preserve the file header and the `ddl/`, `data/`, `config/`, `docs/` subfolders (user may have added files).

### Phase 4: Generate Both PR Messages

Always display both, regardless of which PR is being opened right now:

- **Feature/Fix → Dev** (full) — for the staging PR you are opening now.
- **Dev → Master** (short) — save and reuse when promoting `dev` to production.

---

## Output templates

Read `~/.claude/docs/pr-message-templates.md` before writing. It holds the per-ticket `CHANGELOG.md` layout (stable header, one version section per release, newest first), PR Message 1 (Feature/Fix → Dev, under 25 lines) and PR Message 2 (Dev → Master, under 20 lines). Never leave the literal `{jira-site}` in the output.

### Git tag (after the Dev → Master PR is merged)

On `master` after `git pull`: `git tag -a X.Y.Z -m "Release X.Y.Z: <summary>"` then `git push origin X.Y.Z`. No `v` prefix; **X** major, **Y** minor, **Z** patch; skip when no version was assigned.

---

## Jira Status Check (Phase 5)

After the PR messages are shown, check the Jira ticket parsed from the branch
(resolve the site and `cloudId` once via `getAccessibleAtlassianResources`; don't hardcode them).
Skip when there is no ticket (slug-keyed ad-hoc work).

| PR target | Target Jira status |
| --- | --- |
| Feature → `dev` | `Testing` |
| `dev` → `master` | no change (`Ready For Release` was set when the PR merged into `dev`) |

1. Read the ticket's current status (`getJiraIssue`).
2. Already at or past the target status: say so and change nothing.
3. Otherwise **notify and ask** (`Move PROJ-1234 from "<current>" to "Testing"?`), and
   transition only after the user confirms. Jira changes are visible to others.
4. Transition by **status, not by name**: the transition name often differs from the
   target status. Read the ticket's allowed transitions (`discover` →
   `executeRead`), pick the one whose target status matches, then
   `transitionJiraIssue` with that `transitionId`. If no allowed transition reaches
   the target, report the available ones instead of guessing.
5. The PR is opened by the user, so transition when they confirm it is open, and add
   the PR link as a Jira comment (`addOrEditJiraIssueComment`).
6. Report the status the transition returned, then update the logbook row
   (`/logbook add`, `status` = `Testing`; when the user later reports the PR merged into `dev`, offer `Ready For Release` the same way).
7. For a PR to `master`, make no Jira change: remind the user that CAB approval moves the
   ticket to `Deployment` and the finished deployment to `PAT` (the user moves those).

---

## After review

The agent only creates files and shows both PR messages; the user runs `git add release/<TICKET-ID>/`, the commit (`/commit` can generate it) and the push, then opens the **Feature → Dev** PR with PR Message 1. Later, when promoting `dev` to `master`, the user opens that PR with PR Message 2.

Before finishing, check: every named file, method and test appears in `git diff origin/dev...HEAD`; the ticket ID and version (no `v`) came out right; the changelog path has no date; the existing changelog was appended, not overwritten; both PR messages respect the line limits (25 / 20); the Jira status was checked and any transition was confirmed by the user; the logbook row carries the PR status and link.
