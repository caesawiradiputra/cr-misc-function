# Git, pull requests and releases

## Branch flow

```mermaid
flowchart LR
  W["work branch<br/>(from {{STAGING_BRANCH}})"] -->|merge commit| T["{{TEST_BRANCH}}<br/>testing"]
  W -->|squash| S["{{STAGING_BRANCH}}<br/>staging"]
  S -->|merge commit| P["{{PROD_BRANCH}}<br/>production"]
```

- Work branches use `{{WORK_PREFIXES}}` and start from `{{STAGING_BRANCH}}`.
- Work branch to `{{TEST_BRANCH}}` with a merge commit, for testing. Small
  fixes found in testing go on the same work branch. Then work branch to
  `{{STAGING_BRANCH}}` as a squash merge. Then `{{STAGING_BRANCH}}` to
  `{{PROD_BRANCH}}` with a merge commit. Why: staging and production keep one
  clean commit per piece of work, and nothing untested reaches staging.
- `{{TEST_BRANCH}}` may carry several work branches at once. On a conflict,
  reset it to `{{STAGING_BRANCH}}`; do not resolve.
- Reviews (Blocker and High fixed) come before the PR into `{{TEST_BRANCH}}`
  when it deploys at once. Why: the test environment would otherwise run
  unreviewed code.
- No test environment? Drop `{{TEST_BRANCH}}`: work branch to
  `{{STAGING_BRANCH}}` (squash) to `{{PROD_BRANCH}}` (merge commit).
- Never amend or force-push `{{STAGING_BRANCH}}` or `{{PROD_BRANCH}}`.
  Something missed after a squash merge goes in a small follow-up PR.
- After a squash merge, never reuse the old branch. Start the next PR on a new
  branch from current `{{STAGING_BRANCH}}`. Why: a PR must not carry commits
  already merged.
- Delete merged branches by a hand-started workflow (dry run first) that
  deletes only branches squash-merged into `{{STAGING_BRANCH}}` with nothing
  pushed after. Why: a branch tested on `{{TEST_BRANCH}}` must live until it
  reaches staging.
- `git fetch` before saying a branch is missing.

## Pull requests

- Before starting a new branch, ask the owner to merge PRs that are ready.
  Why: no tokens go to conflicts.
- Related fixes go on the one open PR. A new PR only for unrelated work or after
  the open one merged. Update the title and body when the scope grows.
- A PR to `{{STAGING_BRANCH}}` is complete when it opens: changelog line,
  docs, `CLAUDE.md`, knowledge pages. Why: it is squash-merged; nothing lands
  after.
- PR bodies follow the template (`assets/pr-template.md`), with the
  **Who did what** line and a "Not in this PR" list.
- Merging is always the owner's.
- Labels that switch off a CI rule (for example "no docs needed") are added
  only by the owner, and last, after the final push. Why: an agent must not open
  its own way out.

## Commits

- Conventional Commits plus gitmoji: `✨ feat(scope): add quote stages`,
  `🐛 fix(scope): ...`, `📝 docs: ...`, `♻️ refactor: ...`, `🔧 chore: ...`.
- Commit and push only when asked. Stage named paths; never `git add -A`.
  Why: no stray or secret files.

## Changelog and versions

- Each PR to `{{STAGING_BRANCH}}` adds plain lines under **Unreleased** in
  `CHANGELOG.md`. Why: release notes write themselves.
- A release moves Unreleased into `release/<version>/CHANGELOG.md`, bumps the
  `Version:` line in `README.md`, `CLAUDE.md` and the manifest, merges
  `{{STAGING_BRANCH}}` into `{{PROD_BRANCH}}` and tags `v<version>`.
- Release notes sections: Added, Changed, Fixed, Deprecated, Removed.
- Version numbers: a fix release (bug fixes, wording, looks) raises the third
  number; a feature release raises the second and resets the third; the first
  number changes only when users must act.
- Bugs are grouped by a milestone per minor version. The fixing PR says
  `Fixes #<n>`.
- Release only when something is ready to share.

## Rollback

- No update destroys or breaks data. Back up right before every update.
- Keep the last few deploy revisions and versioned images; rollback moves
  traffic back, with no rebuild.
- Migrations expand and contract; no down-migrations in production.
- Configuration is versioned; going back writes the old value as a new version.
- Deprecate before removing anything outside callers use: mark it, name the
  release that removes it, log one warning per call, fail CI when that release
  comes.

## CI minutes

- One CI run per PR: build, review, fix and re-check on the local branch, push
  once when ready, plus one push per CI fix. Reviewers never push.
- Target under `{{CI_TARGET_MINUTES}}` minutes: cache dependencies, run tests in
  parallel, a path filter (docs-only changes skip the test jobs), cancel older
  runs on a new push, skip draft PRs.
- A PR into `{{TEST_BRANCH}}` runs minimal or no CI; the full CI runs on the PR
  into `{{STAGING_BRANCH}}`. Run the local checks before the `{{TEST_BRANCH}}`
  PR and say so in its body.
- Pin actions to commit SHAs; let a dependency bot update them.
- When CI is not available (minutes used up), prove the PR with the full local
  check (`{{CHECK_COMMAND}}`) and paste the result in the PR body.
- A docs-and-changelog check can fail a PR without its changelog line.
