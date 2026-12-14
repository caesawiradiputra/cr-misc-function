# Docs, decisions and memory

## Decisions record why

- Every design choice goes in `{{DECISIONS_FILE}}` as a numbered row
  (`D-001`): the decision, a short why (one or two plain sentences), who chose it
  (the owner, Claude, or both) and the date. Why: easy to find and refer to
  later; nobody reopens a decision without knowing its reason.
- Every rule in the rules files ends with its why and its source in brackets:
  `Why: ... [owner, 2026-12-05]`.
- Founding principles are never edited in place. Add a dated amendment with the
  owner's yes and a decision row.

## Status words

- Three words mark what exists, the same in every language:
  - **Built**: in the code today and covered by tests. Check the code first.
  - **At go-live**: not running yet, but in place before the first real users
    start.
  - **Later**: planned, after go-live, or on request.
- A PR that builds, drops or delays something a status doc mentions, or moves a
  date, updates those marks in the same PR. Why: clients and buyers read them.
- Never use internal planning words (phase numbers, "layer") in text for
  clients.
- Say what is assumed or faked in a demo, so nothing is mistaken for a real
  feature.

## Knowledge bundle (optional)

- Long rules and file-by-file detail live in a knowledge folder
  (`{{KNOWLEDGE_DIR}}`), not in `CLAUDE.md`. A short start page (under 60 lines)
  says what to read for which task; an index lists every page. Write it with the
  `okf-writer` skill (OKF format: one concept per file, front matter, `index.md`,
  `log.md`).
- A PR that changes a route, file, setting, migration or screen updates its
  page and adds a `log.md` line.
- Pages start as `status: draft`. Only the owner marks a page verified. Agents
  never add it.

## Sweep after a correction

- After changing a claim, a name or a rule value (a threshold, a timeout, a
  default), grep for the old one: comments, docstrings, docs, `CLAUDE.md`,
  changelog lines, runbooks.
- Look before writing: read a file, or `git status`, before overwriting one this
  session did not create. Why: an untracked file has no undo.
- Check the code next to a fix for the same defect.

## Memory upkeep

For tools with a project memory (a memory folder, `MEMORY.md`):

- Save in the turn you learn it. Save what a new session would have to ask the
  owner again: rules, decisions, preferences, where things are.
- One file per subject, not per fact. Front matter with `name` and a one-line
  `description`. Keep each file under about 4 KB; split by a narrower subject.
- The index (`MEMORY.md`) holds one-line pointers and the owner's standing
  rules. Each rule line carries the date, time and zone and who said it:
  `(Owner 2026-12-05 20:09 {{TIMEZONE}}) RULE NAME: ...`.
- When a rule changes, edit the line (say what it replaced). Do not add a
  second line that contradicts the first.
- Do not save what the repo already records (code structure, history,
  `CLAUDE.md`) or what matters only to one thread.
- Memory is working notes. Check anything that might have changed before acting
  on it.
- Private details of the owner's life stay out of the repo and shared files.

## Owner-facing docs to keep in step

List the project's status docs in its `CLAUDE.md` (security overview, support
plan, timeline, FAQ, offer notes). Each has a `Version:` or `Updated:` line;
bump it when its content changes.
