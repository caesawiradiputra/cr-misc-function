# Path D: recheck the requirement only

Loaded on demand by the `jira-ticket-kickoff` skill.

For when you're already deep into a ticket — possibly in another repo's session entirely — and just want to know whether the requirement moved, without redoing the branch checkout or the full commit recap. This is the cheap, repeatable way to answer "did anything change," and it's safe to run as many times as you want: it never touches git and never overwrites what's already recorded.

### Step 1d: Confirm there's something to recheck against

Look for `release/<TICKET-ID>/docs/requirement.md`. If it doesn't exist, there's no prior snapshot to diff against — tell the user and fall back to Step 1/Path A instead (this is effectively a first kickoff, not a recheck).

### Step 2d: Re-fetch fresh

Run Step 1 and Step 1b exactly as written — always a live re-fetch, never trust a cached read, since a stale check is the whole failure mode being fixed here.

### Step 3d: Diff against what's recorded

Compare the freshly-fetched `PROJ-` description and any linked `IN-` ticket content against what's currently written in `requirement.md`'s Description / Related Tickets sections. Call out plainly:
- What's new or changed (and where — the `PROJ-` ticket itself, or the linked `IN-` ticket)
- What's unchanged
- Anything that now reads as a conflict with work already committed on the branch (worth a quick `git log`/`git diff` glance if the drift looks substantial — but that's a targeted look, not the full Step 6b recap)

### Step 3d-ii: Diff the attachment list — a required step, not an optional extra

This is its own checkpoint, not a footnote to Step 3d: Path D exists because a description-level diff alone already missed a real drift once (an updated requirement that only showed up in an attachment). Skipping this half of the comparison reproduces that exact failure. Every Path D run must end with an explicit line about attachments — never leave it out of the report just because the description-level diff already found something else to talk about.

Diff the freshly-fetched `attachment` metadata (on both the `PROJ-` ticket and any linked `IN-` ticket) against `requirement.md`'s Attachments section:
- **`requirement.md` has no Attachments section** (it predates this skill revision, or was never scaffolded with one) — don't skip the check because there's nothing to compare against. Report the current attachment list as a first-time baseline instead, say so explicitly, and add the section via Step 4d so the next recheck has something real to diff.
- **Count, filenames, or dates changed** — since attachment content is opaque to this skill, don't try to guess what changed inside the file. Say plainly which attachment(s) are new/changed/removed and on which ticket, and ask the user to open it and check manually, or paste the relevant updated content directly.
- **Unchanged** — say so anyway, in one line. A recheck that mentions nothing about attachments is indistinguishable from one that forgot to check them.

### Step 4d: Record the drift, don't silently overwrite

If there's drift — in the description, a linked ticket, or the attachment list — ask whether to append a dated section to `requirement.md`:

```markdown
## Requirement Update — <date>

<what changed and where it came from (PROJ- ticket edit, linked IN- ticket, or an attachment that needs manual review) — include a refreshed Attachments list if it changed>
```

Append only — never edit or delete the original Description/Acceptance Criteria/Related Tickets/Attachments sections. That original text is the record of what the requirement said when the branch was created; the point of Path D is to layer updates on top where they're visible, not to quietly rewrite history. If there's no drift at all, just say so — no file changes needed.

No branch operations, no brainstorming hand-off — this path ends at reporting the drift (and the update note, if the user wants it recorded).
