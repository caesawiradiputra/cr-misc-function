---
description: Generate Conventional Commit + gitmoji message from staged changes, review, refine, and commit
argument-hint: "[guidance text, or 'amend' to refine HEAD's message]"
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git branch:*), Bash(git commit:*), Bash(git reset:*), Bash(git add:*)
---

# Commit

Generate a **Conventional Commits** message with a **gitmoji**, review it with the user, refine on feedback, and create the commit. Separate primary from secondary changes and recommend a split when it helps.

## Argument Routing

| `$ARGUMENTS` | Behavior |
| --- | --- |
| *(empty)* | Full flow: analyze → generate → review → commit |
| `amend` | Read `HEAD` with `git log -1 --format=%B`, go to Phase 3 (review), finish with `git commit --amend -F` |
| anything else | Upfront guidance for generation (e.g. `/commit emphasize the bug fix`) |

## Phase 1: Analyze

1. `git status`. Nothing staged → say so and suggest `git add <paths>` or `git add -p`. Merge conflicts → ask the user to resolve first. If the workspace root is not the repo, run git from the folder that holds `.git`.
2. `git diff --staged`. Never rely on chat history for what changed.
3. `git branch --show-current`. Pattern `feat/PROJ-1000-description` gives ticket `PROJ-1000`.

**Primary changes** drive the type: new routes, handlers, functions or classes; logic changes; behavior-affecting config; schema changes; bug, security and performance fixes. **Secondary changes** go in the body: docstrings, type hints, import order, formatting, restructuring without logic change, dev dependencies, logging, comments, dead code.

If any primary change exists, the type follows it, whatever the line count (200 lines of docstrings + 10 lines of new logic = `feat`). With only secondary changes, the type follows those.

## Phase 2: Generate

Subject: `<gitmoji> <type>(<scope>): <description>`. Imperative mood, lowercase except proper nouns, no trailing period, at most 72 characters. Scope is one lowercase word (hyphens allowed, at most 15 characters, e.g. `auth`, `db-pool`); skip it, or use `core` or `infra`, when the change spans unrelated modules.

| Gitmoji | Type | Use for |
| --- | --- | --- |
| ✨ | `feat` | New feature, endpoint, capability, new config or schema |
| 🐛 | `fix` | Bug fix, logic error, crash, config or schema fix |
| 🚀 | `perf` | Performance improvement |
| ♻️ | `refactor` | Restructuring without behavior change |
| 📝 | `docs` | Documentation, docstrings, README |
| 🧪 | `test` | Test additions, updates, fixes |
| 📦 | `build` | Dependencies, packaging |
| 🔧 | `ci` / `chore` | `ci`: CI/CD configuration or scripts. `chore`: type hints only, logging only, tooling |
| 🎨 | `style` | Formatting, lint fixes |
| 🔒 | `security` | Security fix or hardening |
| 🗑️ | `chore` | Remove dead code, unused files |
| 🏗️ | `arch` | Major architecture change |
| ⏮️ | `revert` | Revert a previous commit |

Body (optional): blank line after the subject, say WHAT and WHY (not HOW), at most 4 bullets, secondary changes as supporting details.

Footer, when it applies: `Refs PROJ-XXXX` (related ticket) or `Closes PROJ-1234` (resolves it); always one of them when the branch name carries a ticket ID. `BREAKING CHANGE: <description>` whenever behavior or an interface breaks.

```text
🐛 fix(parser): resolve null reference in token validation

- Add null checks before accessing token properties
- Handle the expired-token edge case

Closes PROJ-5678
```

## Phase 3: Review and refine

Show the message in a fenced `text` block and **always ask** (never commit without review, and never leave the user to commit by hand, since gitmoji does not copy-paste reliably in a terminal):

```text
What would you like to do?
1. Commit: create the commit with this message
2. Refine: tell me what to change
3. Split: divide the staged changes into several commits
4. Cancel: do nothing; staged changes stay intact
```

On **Refine**, apply the feedback (too long → trim the subject and move detail to the body; too vague → add specifics; wrong type → re-check against the diff; wrong scope; missing context → add a WHY line; emphasize X → reorder the body; add or remove the ticket footer), keep the Phase 2 rules, re-present, and offer the same options. After 2 or 3 rounds without convergence, re-run Phases 1 and 2 from the diff. On **Cancel**, confirm the staged changes are intact.

## Phase 4: Commit

Never pass the message with `-m` (console encoding mangles the emoji). Write it to `.git/COMMIT_MSG_CLAUDE.txt` with the Write tool (UTF-8), then run `git commit -F .git/COMMIT_MSG_CLAUDE.txt` (add `--amend` for amend mode), `git log --oneline -1`, and delete the file. Report the new hash and subject. Use the shell syntax of the session (bash or PowerShell).

## Splitting

Recommend a split (or accept the user's choice) for multiple unrelated primary changes, a primary change plus a large standalone refactor, or different modules with different types. Propose the grouping first (files and subject per commit), and after confirmation run `git reset`, then for each group `git add <its files>` and Phases 2 to 4. Name the paths; do not use `git add -A` or `git add .` when the tree holds the user's other edits.

## Critical rules

1. Only run `git commit` when the user invoked `/commit` or explicitly said to commit. Finishing an implementation or staging files is never permission; if in doubt, stage and stop.
2. Always review with the user before committing.
3. Secondary changes go in the body, never in the title.
