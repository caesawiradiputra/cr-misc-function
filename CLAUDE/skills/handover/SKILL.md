---
name: handover
description: On request, build a per-ticket inventory of the platforms and objects a ticket touches (DataWorks nodes, tables, Flink jobs, cloud storage) so a replacement can take over, and post it as one Jira comment. Use only for "/handover", "update the handover", "handover for PROJ-1234", "who takes over", or when the user says they will be away from a ticket. It is not triggered by commits, PRs or plans.
---

# Ticket handover

If the main person on a ticket is away, whoever takes over must see where the change lives, above
all for work outside git. The handover is an inventory of platforms and objects with an
environment and a state (`planned` or `touched`). It records where to look, not what changed.

## What it is

- `release/<TICKET>/docs/HANDOVER.md` (committed): branch, an `Objects` table
  (`Platform | Locator | Object | Env | State | Source`) and `Notes` (PR and BAST links go here).
- Helper: `python3 ~/.claude/skills/handover/handover.py <command> --ticket <TICKET> [--repo <path>]`.
  It is local and never talks to Jira or a platform. `--repo` defaults to the git top level of the
  current directory.
- Commands: `init --branch B`, `add`, `remove`, `note --text T`, `set --branch B`, `show`, `check`,
  `render --jira-status S --date D`.

## Procedure (only when asked)

1. Resolve the ticket from the branch name; ask when there is none (slug work has no handover).
2. Build the inventory from what already exists: `release/<TICKET>/` (the ddl, flink, config and
   data folders, `CHANGELOG.md`), `scratch/<TICKET>/CONTEXT.md`, the BAST page if one exists, and
   the session so far. Run `handover.py init --ticket <TICKET> --branch <branch>` first when `HANDOVER.md` is missing, then `add` one row per
   object (`--state touched` for applied changes, `planned` for named but not applied).
3. Run `check`; it lists files in the change folders with no inventory row.
4. Ask once: "any objects touched outside this session?" and record each answer with `add` and a
   `note` saying the user reported it.
5. Run `render --jira-status <read from Jira> --date <today>` and show the text.
6. After the user's OK, post it with `addOrEditJiraIssueComment`. To update an earlier post, list
   the ticket's comments and edit the newest one whose first line is
   `Handover inventory for <TICKET> (edited in place)`; create a comment only when none exists.
   If the edit is refused (another author's comment), create a new marker comment. The Jira
   description is never edited. If Jira is unreachable, keep the file and say the post was skipped.
7. Commit `HANDOVER.md` only when the user asks.

What does not count as an object: comments, TODOs, reading or querying an object. Locators:
DataWorks `workspace / workflow / node`; databases `host / database / schema / table`; Flink
`job`; OSS `bucket / prefix`. Never record secrets: the helper refuses assignments such as
`password=`, `token:` or a URL with credentials (`--allow-secret-like` overrides after a look).

## Taking over

1. Open the Jira handover comment: status, objects by platform, branch and notes.
2. Check out the branch and resume with the kickoff skill, or run `handover.py show`.
3. Open the objects with the locators in the table; read `Notes` for blockers and who to ask.
4. Continue the same file; run `/handover` again to refresh the Jira comment.

## Rules

- Nothing is committed, pushed or posted without the user's OK.
- `check` scans `release/<T>/{ddl,flink,config,data}` and `scratch/<T>/`, and skips
  `scratch/<T>/docs/` and `CONTEXT.md`.
