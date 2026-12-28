# Execution Discipline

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
- **Before saying something doesn't exist or hasn't happened, check the source
  that would show it.** If you did not check, say "not checked", never "not seen"
  or "missing".
  - Git refs: `git fetch --all --prune` first, then list (`git branch -a` only
    shows what is already fetched).
  - CI runs: `gh run list --workflow <file>` for every workflow the change
    involves, not only the one already open.
  - Images and tags: the registry or `git ls-remote --tags origin`; a workflow
    run name is not proof of the pushed tag.
  - PRs and ticket status: `gh pr view` or Jira; deployment dates: the CAB
    register.

  (Added 2026-09-04, a lakehouse-platform repo session: told the user "there's
  no develop branch" after checking only local refs; `origin/develop` existed
  the whole time but had never been fetched in this clone. Broadened 2026-11-09,
  PROJ-1901: called the `1.0.0` image build unconfirmed after listing only
  `sync-dags.yml` runs; the `docker-image.yml` run had succeeded.)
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
