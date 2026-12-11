# Changelog — bruno-folder-scripts: folder scripts and one-at-a-time filters in bruno-collection

**Ticket:** none (own-initiative tooling change, keyed by slug)
**Branch:** chore/claude-code-setup

All notable changes for this change are documented here. Newest entry on top.

---

## [Unreleased] — 2026-12-01

**Type:** Feature

### 📝 Summary

`generate` and `sync` of the `bruno-collection` skill now write random requests in the
"scripts live in the collection folder" layout. Routes of one tag that need different
value sets get a sub-folder each (`<tag>/<segment>`); the `folder.yml` before-request
script holds the constant lists (`UPPER_SNAKE_CASE`, seeded only from values the code
shows) and the `random_<field>` setup; the random request is thin. A route with two or
more optional query parameters sends one optional filter per call, chosen at random.
The "Known gap" line in `SKILL.md` is removed.

### 📋 Changes Made

**Files Modified**

- `CLAUDE/skills/bruno-collection/scripts/bruno_values.py` — `random_parts`,
  `param_setter`, `compose`, `filter_code`, seeded lists and year/count ranges;
  `random_request` is built on them and its output is unchanged
- `CLAUDE/skills/bruno-collection/scripts/bruno_identity.py` — `group_folders` and
  `plan(..., group=)`
- `CLAUDE/skills/bruno-collection/scripts/bruno_render.py` — sub-folders, `folder.yml`
  scripts, thin requests, disabled optional filters, `Rendered.folder_scripts`
- `CLAUDE/skills/bruno-collection/scripts/bruno_docs.py` — concept text, tag and log
  line for folder scripts
- `CLAUDE/skills/bruno-collection/scripts/bruno_collection.py` — comment only
- `CLAUDE/skills/bruno-collection/SKILL.md`, `references/bruno-format.md`,
  `docs/superpowers/specs/2026-11-02-bruno-collection-design.md` — the rules, the
  `folder.yml` script shape and the change-log entry
- `tests/` — new tests for each layer; `tests/support/bru_mock.js` runs scripts in order
  with `req.getUrl` and `req.setUrl`; `tests/support/bruno_node.py` is the shared runner

### ⚠️ Behaviour Changes

- New requests: the setup moves from the random request to the `folder.yml` script
  when this run writes that `folder.yml` and the folder holds one endpoint.
  Otherwise it stays in the request (add-only never rewrites a `folder.yml`).
- A collection without `globalThis.__lib` keeps the old flat layout and inline helpers.
- Optional query parameters of a route with two or more are listed disabled in the
  random request; one of them is added to the URL by the request script.
- Not checked in Bruno: `req.setUrl` with a value that contains a space.

### 🧪 Testing

`uv run pytest` (764 passed), `uv run mypy .`, and the bruno tests on Python 3.9
(`uv run --no-project --python 3.9 --with pytest --with pydantic --with pydantic-settings python -m pytest tests/test_bruno_*.py`, 243 passed).
`ruff check` and `ruff format --check` still report the findings that were already in
`bruno_fake.py` and `bruno_collection.py` before this change.
`template_sync.py verify` agrees.
