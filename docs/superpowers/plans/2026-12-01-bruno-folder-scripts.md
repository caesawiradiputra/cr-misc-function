# bruno-collection: folder scripts and one-at-a-time filters Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `generate` and `sync` write random requests in the "scripts live in the collection folder" layout: sub-folders per route group, a `folder.yml` before-request script with UPPER_SNAKE_CASE value lists, thin random requests, and optional query filters sent one at a time.

**Architecture:** `bruno_values` stops returning one wrapped script and returns parts (setter statements with their constants, request-only lines, filter list); `bruno_identity.plan()` assigns `tag/segment` folders over the full discovered set; `bruno_render` decides per folder whether the setup goes in a new `folder.yml` or stays in the request, and writes the thin request. `bruno_docs` wording follows. Add-only is kept by never relying on a `folder.yml` this run did not write.

**Tech Stack:** Python 3.9+ stdlib only (skill scripts), pytest, node (script execution tests), ruff, mypy.

**Spec:** the task brief of 2026-12-01 plus `CLAUDE/skills/bruno-collection/SKILL.md` ("Scripts live in the collection folder, not in the requests", "Optional query parameters are sent one at a time", Hard rules, Limits "Known gap"). Design: `docs/superpowers/specs/2026-11-02-bruno-collection-design.md`.

## Global Constraints

- Edit and test in the mirror `CLAUDE/skills/bruno-collection/` (`tests/support/bruno_loader.py` imports it); copy to `~/.claude/skills/bruno-collection/` at the end. Before the work, `diff -rq` shows no drift (only `.mypy_cache`/`.ruff_cache` in the live copy) and `git status` is clean.
- Python 3.9 and newer, stdlib only, `from __future__ import annotations`; run pytest on 3.9 and 3.12, plus `ruff check`, `ruff format --check`, `mypy`.
- Add-only: sync never rewrites an existing `folder.yml` or request. A collection without `globalThis.__lib` (central_helpers False) keeps the old output exactly (flat tag folders, inline helpers, no lists).
- Lists are seeded only from values the code shows (`fixed_value` origins docstring, example, model example, default, and every enum member). A field with no such value gets no list and keeps its current generator. Never pad a list.
- No company data in the repo, tests or examples: neutral names only (tag `catalog`, routes `/a` and `/b`, values `CODE-A`, `CODE-B`). Nothing from the reference collection is copied.
- No secrets in any file. `encodeUrl` is on: never pre-encode the filter value.
- Commit nothing until the user says so (global rule); work on `chore/claude-code-setup`.

## Decisions fixed by this plan

1. **Grouping rule.** Within one tag folder, endpoints are siblings when they share the parent path (path minus its last segment) and the same set of `(param name, location)` pairs, and the last segment is static (not `{param}`). If a sibling set has two or more distinct last segments, each of its endpoints goes to `<tag>/<last segment>` (`windows_safe(safe_name(segment))`). Everything else stays in the tag folder. Grouping runs over all discovered endpoints, so an endpoint's folder never depends on what the collection already holds. Only when `central_helpers` is true.
2. **Where setup goes.** The folder script holds the setup only when the folder's `folder.yml` is written in this run **and** exactly one endpoint is added into that folder. In any other case (existing `folder.yml`, two endpoints such as GET and POST on one path, a flat tag folder with several routes) the setup stays in the random request's own script, with its constants at the top of that script. This is an exception to "never copy a list into a request": there is no shared place for it. SKILL.md says so.
3. **Constants.** List name: upper-snake of the field, plus `S` (`asset_code` to `ASSET_CODES`); a name that already ends in `S` gets `_VALUES`. Body-field clash variables (`random_body_x`) give `BODY_X...` because the name comes from the variable. An unconstrained integer field whose name contains `year` or ends in `count`, `qty`, `quantity`, `limit` or `size` gets `<FIELD>_MIN` and `<FIELD>_MAX`: for a year `_MAX = new Date().getFullYear()` and `_MIN = _MAX - 20`; for a count 1 and 10. Order of precedence: enum list, then range, then example list, then the current generator. A string body field whose `fake_expr` is a real format call (uuid, KTP, date, e-mail, phone, name) keeps it; the example list applies only when `fake_expr` is `None` or a bare quoted literal. Query, path and header parameters have no fake call today, so the example list applies directly.
4. **Filters.** A route with two or more optional query parameters is in filter mode: the setup sets `random_<field>` for all of them plus `random_filter_name` and `random_filter_value`; the random request keeps required query parameters enabled, lists each optional one disabled with its `{{random_<field>}}` value (not in the URL), and its script ends with the one-line `req.setUrl(...)`. The joiner is `"&"` when the request URL already has a `?` (a required query parameter or an auth query parameter), else `"?"`. Header and body optionals are not filters.
5. **Folder script runs before the fixed request too.** It may only call `bru.setVar`. `req.setBody` (list body, or model plus embedded fields) and `req.setUrl` always stay in the random request's own script.
6. **OKF tag.** The concept tag is `item.folder.lower().replace("/", "-")`.

## Review Focus

- Fixed request in the same folder as a folder script: the script must not touch the request (`req` calls) when run before it. Pinned in Task 3.
- Sync into a sub-folder whose `folder.yml` already exists: the new random request stays self-contained and still sets its variables. Pinned in Task 4.
- Filter route with no required query parameter: the URL gets `?`, not `/path&x=y`. Pinned in Task 3.
- GET and POST on the same last segment, or two unrelated routes in a flat tag: no shared folder script, no variable overwritten. Pinned in Task 3.
- A route with exactly one optional query parameter, and a field with no code value: no filter mode, no empty list, no `pick([])`. Pinned in Task 1 and Task 3.

---

### Task 1: Value layer returns parts, with seeded lists and filters

**Files:**
- Modify: `CLAUDE/skills/bruno-collection/scripts/bruno_values.py` (`random_request` and `_body_vars`, around lines 560-703)
- Modify: `tests/support/bru_mock.js`
- Test: `tests/test_bruno_values.py`

**Interfaces:**
- Produces, in `bruno_values`:
  - `@dataclass class Setter: var: str; code: str; consts: tuple[tuple[str, str], ...] = ()`. `code` is one `bru.setVar(...)` statement; `consts` are `(NAME, JS literal)` pairs.
  - `@dataclass class RandomParts: setters: list[Setter]; request_lines: list[str]; filters: list[str]; incomplete: list[Incomplete]; body_template: str | None`. `filters` holds the `random_` variable names of the optional query parameters when there are two or more, else `[]`.
  - `def random_parts(endpoint: Endpoint, seed_lists: bool = False) -> RandomParts`.
  - `def filter_code(filters: list[str]) -> str`: JS that reads `bru.getVar` of each filter variable and sets `random_filter_name` (the field name without the `random_` prefix) and `random_filter_value` (`String(...)`).
  - `def compose(consts: list[tuple[str, str]], lines: list[str], central: bool) -> str`: the wrapped script (`{` ... `}`), helpers line or inline prelude as `_wrap` does now, constants first with the comment `// Edit these lists: one value is picked at random for each request.` when any constant exists.
  - `def list_const_name(var: str) -> str` and `def range_const_names(var: str) -> tuple[str, str] | None`.
- Keeps: `random_request(endpoint, name_prefix, central)` and `random_js(...)` with their current output (seed_lists False); `random_request` is rewritten on top of `random_parts` + `compose`.

- [ ] **Step 1: Extend the node mock** so a pipeline can run in order on one state. In `tests/support/bru_mock.js` accept `"scripts": [...]` (run in order, shared `bru` state) besides `"script"`, and `"url"` (initial URL); add `req.getUrl()`, `req.setUrl(u)`; output gains `"url"`. The old input shape and output keys stay valid. Add `run_pipeline(scripts: list[str], url: str = "") -> dict` next to `run_js` in `tests/test_bruno_values.py`.

- [ ] **Step 2: Write failing tests** in `tests/test_bruno_values.py`:
  - `test_seeded_list_from_docstring_example`: GET param `asset_code` str required, docstring `Example input parameter` block with `asset_code: CODE-A`; `random_parts(ep, seed_lists=True).setters` has var `random_asset_code`, consts `(("ASSET_CODES", '["CODE-A"]'),)`, code `bru.setVar("random_asset_code", pick(ASSET_CODES));`.
  - `test_seeded_list_holds_every_enum_member_and_skips_double_brace_values`: enum `["CODE-A", "CODE-B"]` gives both; an enum member containing `{{` gives no list and a `TODO` incomplete entry as today.
  - `test_no_code_value_means_no_list`: param with no example, default or enum: `consts == ()` and the code is the current generator, never `pick([])`.
  - `test_year_and_count_ranges`: unconstrained int `manufacturing_year` gives consts `MANUFACTURING_YEAR_MIN` and `_MAX` (`new Date().getFullYear()` form); int `item_count` gives `1` and `10`; `year` with `ge: 2000` keeps the current constraint path (no range consts); an enum on a year field wins over the range.
  - `test_list_const_names`: `asset_code` to `ASSET_CODES`, `region` to `REGIONS`, `status` to `STATUS_VALUES`.
  - `test_filters_listed_only_for_two_or_more_optional_query_params`: two optional query params give `filters == ["random_a", "random_b"]`; one gives `[]`; an optional header does not count.
  - `test_filter_code_picks_one_filter` (node, `run_pipeline`): setters then `filter_code` leave `random_filter_name` in the filter names and `random_filter_value` equal to that variable's value as a string, over 40 runs, every filter seen.
  - `test_random_request_output_is_unchanged_without_seeding`: an existing-style endpoint renders the same script text as before (compare with a literal copied from the current output).
  - `test_list_body_keeps_set_body_in_request_lines`: a list body puts `req.setBody(...)` in `request_lines`, never in `setters`.

- [ ] **Step 3: Run to see failure.** `uv run pytest tests/test_bruno_values.py -k "seeded or ranges or const_names or filters or filter_code or unchanged or request_lines" -v` fails (names not defined).

- [ ] **Step 4: Implement** `Setter`, `RandomParts`, `random_parts`, `filter_code`, `compose`, `list_const_name`, `range_const_names`, and rewrite `random_request` on them. Seeding goes through `fixed_value` (so the `{{` guard and the origin come for free): enum members from `item.constraints["enum"]`, other origins give a one-element list. Seed only for query, path and header params and for body fields per decision 3. Bodies keep `_body_vars` rules (text vs `JSON.stringify`, `random_body_` clash); the setter code for a seeded body field is `pick(NAME)` wrapped the same way. Filters are detected in `random_parts` from `endpoint.params`.

- [ ] **Step 5: Run the whole file.** `uv run pytest tests/test_bruno_values.py -q` passes, including every old test.

### Task 2: Folder grouping in the plan

**Files:**
- Modify: `CLAUDE/skills/bruno-collection/scripts/bruno_identity.py` (`folder_for`, `_planned`, `plan`)
- Test: `tests/test_bruno_identity.py`

**Interfaces:**
- Produces: `def group_folders(endpoints: list[Endpoint]) -> dict[str, str]` (identity to folder, only for grouped endpoints); `plan(endpoints, existing, group: bool = False) -> Plan`. `Planned.folder` may now be `tag/segment`; `Planned.files` follows. `folder_for` is unchanged and still returns the tag folder.

- [ ] **Step 1: Write failing tests** in `tests/test_bruno_identity.py` (tag `catalog`):
  - `test_two_routes_with_same_prefix_and_params_get_sub_folders`: `GET /x/a` and `GET /x/b`, same params: folders `catalog/a`, `catalog/b`; files `catalog/a/<name> (fixed).yml`.
  - `test_different_params_stay_in_the_tag_folder`; `test_param_tail_and_single_route_stay_flat`; `test_get_and_post_on_one_segment_share_one_sub_folder` (`GET /x/a`, `POST /x/a`, `GET /x/b`, all same params, so `catalog/a` holds two); `test_group_false_keeps_every_endpoint_in_the_tag_folder`.
  - `test_grouping_ignores_what_the_collection_already_holds`: with `/x/a` already in `existing.docs`, adding `/x/b` still yields folder `catalog/b`.
  - `test_segment_is_made_windows_safe`: a segment `con` becomes `_con`; two segments differing only in case share one folder.

- [ ] **Step 2: Run** `uv run pytest tests/test_bruno_identity.py -q`; the new tests fail.

- [ ] **Step 3: Implement** `group_folders` per decision 1 and call it from `plan` over all `endpoints` when `group` is true; `_planned` takes the folder as an argument.

- [ ] **Step 4: Run** the file; all pass.

### Task 3: Render folder scripts, thin requests, filters

**Files:**
- Modify: `CLAUDE/skills/bruno-collection/scripts/bruno_render.py` (`_entries_random`, `_url`, `_random_script`, `build_request`, `render_collection`, `_add_pair`, `Rendered`)
- Test: `tests/test_bruno_render.py`

**Interfaces:**
- Consumes: Task 1 `random_parts`, `filter_code`, `compose`, `Setter`; Task 2 `plan(..., group=)`.
- Produces: `Rendered.folder_scripts: dict[str, str]` (folder to its `folder.yml` path, for folders whose script holds setup); `build_request(..., folder_scope: bool = False, central: bool = True)` where `folder_scope` means the folder script sets the variables; `_Built.filters: list[str]`. `render_collection(result, name, launch, existing=None, central_helpers=True)` keeps its signature; with `central_helpers` true it passes `group=True` and seeds lists.

- [ ] **Step 1: Write failing tests** in `tests/test_bruno_render.py` (neutral endpoints built with the `ep` helper; run scripts with `run_pipeline`):
  - `test_sub_folders_each_get_folder_yml_with_a_script`: tag `catalog`, `GET /x/a` and `/x/b` with a required `code` param carrying a docstring example `CODE-A`/`CODE-B`: files `catalog/folder.yml` (no script), `catalog/a/folder.yml`, `catalog/b/folder.yml`; the sub-folder script sits under `request.scripts` with type `before-request`, contains `const CODES = ["CODE-A"];` in `a` and the comment `Edit these lists`, and `bru.setVar("random_code", pick(CODES));`. Sub-folder `seq` counts within the parent.
  - `test_random_request_in_a_folder_scope_has_no_script`: that request has no `runtime:` block; its params still list every parameter with `{{random_code}}`; the fixed request is unchanged.
  - `test_folder_script_then_request_sends_the_value` (node): pipeline of folder script, request script gives `random_code == "CODE-A"`.
  - `test_folder_script_never_touches_the_request` (node): the folder script run with a mock that throws on any `req.setBody`/`req.setUrl` call completes, for a route with a list body and for a filter route (those lines are in the request script).
  - `test_filter_mode_request`: route `GET /x/a` with required `code` and optional `region`, `area_id` (both query): Params tab shows `code` enabled and both optionals `disabled: true` with `{{random_region}}`, `{{random_area_id}}`; URL holds `code` only; the request script is exactly the one line `req.setUrl(req.getUrl() + "&" + bru.getVar("random_filter_name") + "=" + bru.getVar("random_filter_value"));` (inside the `{ }` block, one comment line allowed); the folder script sets both variables and the two filter variables.
  - `test_filter_joiner_is_question_mark_without_required_query_param` (node): no required query param: pipeline with `url="/x/a"` ends with `/x/a?<name>=<value>`; with a required one, `&`.
  - `test_one_optional_param_is_not_filter_mode`: a single optional query param keeps today's output (enabled, in URL, no filter variables).
  - `test_get_and_post_in_one_folder_keep_setup_in_the_request`: `GET` and `POST /x/a` (plus `/x/b` so the group exists): `catalog/a/folder.yml` has no script; each random request script sets its own variables with its constants at the top; no variable is set by two scripts with different code.
  - `test_flat_tag_with_several_routes_keeps_setup_in_the_request`; `test_single_route_tag_folder_gets_a_folder_script`.
  - `test_existing_folder_yml_forces_the_request_to_be_self_contained`: `existing.files` contains `catalog/a/folder.yml`; the new random request has the setup inline and the pipeline of only its own script sets the variables.
  - `test_old_collection_output_is_unchanged`: `central_helpers=False` gives flat folders, inline helpers, no lists, no folder script.
  - `test_report_asks_the_user_to_edit_the_lists`: `report_lines()` has a `fill in:` line naming each folder script.
  - `test_request_docs_mention_the_folder_script_and_filters`: "About this request" names the folder script path and, in filter mode, says the filters are disabled in the Params tab and the sent URL is in the Timeline tab.

- [ ] **Step 2: Run** `uv run pytest tests/test_bruno_render.py -q`; the new tests fail.

- [ ] **Step 3: Implement.** `_entries_random(ep, filters)` returns optionals disabled in filter mode; `_url` uses enabled entries only (already does). In `render_collection` compute, per folder, the number of added endpoints and whether `folder.yml` exists in `existing.files` (casefold); `folder_scope = new and count == 1`. Write parent `folder.yml` before a nested one, with its own `seq`. Folder script text: `compose` of the setters' constants and statements, plus `filter_code` when `filters`. Request script text: request-only lines, setters when not folder scope, the `setUrl` line in filter mode with the joiner from decision 4. No `runtime:` block when the script is empty. `_docs` gets `folder_script: str | None` and `filters: list[str]`.

- [ ] **Step 4: Run** the file and `tests/test_bruno_values.py`; all pass.

### Task 4: Docs bundle and sync wiring

**Files:**
- Modify: `CLAUDE/skills/bruno-collection/scripts/bruno_docs.py` (`request_concept` around lines 190-215, `_log_entry`), `CLAUDE/skills/bruno-collection/scripts/bruno_collection.py` (`cmd_sync`)
- Test: `tests/test_bruno_docs.py`, `tests/test_bruno_cli.py`

**Interfaces:**
- Consumes: `Rendered.folder_scripts`, `Planned.folder` (Task 3).
- Produces: concept `files` paths include the sub-folder; concept sentence "Random values are set by the folder script `<path>` (edit the lists there)..." when the request is folder-scoped, else the current sentence; concept tag `item.folder.lower().replace("/", "-")`; log line `Folder script: \`<path>\`` appended to the Creation/Added entry for each folder script written.

- [ ] **Step 1: Write failing tests:**
  - `tests/test_bruno_docs.py::test_concept_files_include_the_sub_folder_and_name_the_folder_script`, `::test_concept_tag_has_no_slash`, `::test_log_entry_lists_folder_scripts`.
  - `tests/test_bruno_cli.py::test_generate_writes_sub_folders_and_lint_is_clean`: generate from a tmp app with tag `catalog` and routes `/x/a`, `/x/b` (use `write_app`-style fixture files); output has `catalog/a/folder.yml`; the report ends with a clean OKF lint and secret scan.
  - `::test_sync_adds_a_new_route_and_never_rewrites_folder_yml`: generate, record bytes of every file, add route `/x/c` to the app, sync: every earlier file byte-identical; `catalog/c/` is new with its own `folder.yml`; a second sync writes nothing.
  - `::test_sync_into_an_existing_folder_without_a_script_stays_self_contained`: a collection generated before this change (build it by hand: `catalog/folder.yml` without script, `globalThis.__lib` in the root script) plus a new route in that folder: the new random request sets its variables itself.
  - `::test_sync_on_a_collection_without_shared_helpers_is_unchanged`: the root script has no `globalThis.__lib`; new requests are inline and flat, as before.

- [ ] **Step 2: Run** `uv run pytest tests/test_bruno_docs.py tests/test_bruno_cli.py -q`; the new tests fail.

- [ ] **Step 3: Implement** the three docs changes and keep `cmd_sync` passing `existing` (already does); no signature change there.

- [ ] **Step 4: Run** the two files; all pass.

### Task 5: SKILL.md, format reference, sweep

**Files:**
- Modify: `CLAUDE/skills/bruno-collection/SKILL.md`, `CLAUDE/skills/bruno-collection/references/bruno-format.md`
- Create: `release/bruno-folder-scripts/CHANGELOG.md` (same shape as `release/bruno-realistic-values/CHANGELOG.md`)

- [ ] **Step 1: SKILL.md.** Delete the "Known gap" line under Limits. Add the grouping rule (decision 1), the folder-scope condition and the flat-folder exception (decision 2), the constant naming and range rules (decision 3), the joiner rule (decision 4), and that the folder script also runs before the fixed request. Then fix every stale statement: the Edit workflow sentence "`sync` still adds new requests with their own inline scripts until the helper writes them thin (see Limits)"; the Random bullet "each random request script starts with `const { rnd, pick, chars, ALNUM } = globalThis.__lib;`" (now only when the setup is in the request); the Naming table row "Folders | One per tag or resource" (sub-folder `<tag>/<segment>`); the sentence "(Checked in the Bruno app only for the folder script ...)" keeps the unverified `req.setUrl` with a space note.
- [ ] **Step 2: `references/bruno-format.md`.** Add the `folder.yml` shape: `request:` with `auth: inherit` and `scripts:` list (`type: before-request`, `code`), marked "app" (user-checked in Bruno 4.3.0), and the unverified `req.setUrl` with a space as "not checked".
- [ ] **Step 3: Sweep.** `grep -rn "inline\|Known gap\|their own\|each random request" CLAUDE/skills/bruno-collection/SKILL.md CLAUDE/skills/bruno-collection/references docs/superpowers/specs/2026-11-02-bruno-collection-design.md` and fix each hit that now contradicts the layout; also the docstring of `bruno_render.py` and comments in `bruno_collection.py:cmd_sync`.
- [ ] **Step 4: CHANGELOG** with Summary, Changes Made (files above), Testing (commands of Task 6).

### Task 6: Verify and mirror

- [ ] **Step 1:** `uv run ruff check . && uv run ruff format --check . && uv run mypy` (repo CI scope) pass.
- [ ] **Step 2:** `uv run --python 3.9 pytest tests -k bruno -q` and `uv run --python 3.12 pytest tests -k bruno -q` pass.
- [ ] **Step 3:** copy the changed files from `CLAUDE/skills/bruno-collection/` to `~/.claude/skills/bruno-collection/`; `diff -rq` between them shows only `.mypy_cache`/`.ruff_cache`.
- [ ] **Step 4:** run `template_sync.py verify` (see `CLAUDE/skills/template-sync/SKILL.md` for the exact call) and apply the repo's bump rule if it reports a changed template file.
- [ ] **Step 5:** run `generate` on a throwaway neutral FastAPI app under the scratchpad, open nothing in the chat except the report; confirm the tree shape, run its folder and request scripts through the node mock, and run `scan` on the output. No commit.

## Self-review

- Spec coverage: item 1 Task 2 and 3; item 2 Task 1 and 3; item 3 Task 3; item 4 Tasks 1 and 3; item 5 Tasks 3 and 4 (add-only, old collections, concepts, log); item 6 Task 5 and 6.
- Types: `Setter`, `RandomParts`, `compose`, `filter_code`, `Rendered.folder_scripts` and `plan(..., group=)` are used with the same names in Tasks 1 to 4.
- Proportion: the plan fixes decisions and tests; bodies are left to the implementer.
