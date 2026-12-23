---
name: jira-ticket-kickoff
description: "Set up or resume a working session for a change, with or without a JIRA ticket. With a ticket ID (\"set up a session for PROJ-1234\", \"start work on PROJ-1234\", \"resume PROJ-1234\"; an Initiation-board key like \"IN-3322\" is first cloned into a PROJ ticket) it fetches the requirement via the Atlassian MCP tools, then syncs dev and creates the fea/fix branch plus release/<TICKET-ID>/ (fresh) or checks out the existing branch and recaps progress (resume). It also gathers reference context into scratch/<TICKET-ID>/. Without a ticket (a quick fix, refactor or tuning pasted as a description) it asks a few clarifying questions and sets up the branch and release folder keyed by a slug. Use whenever the user gives a bare ticket ID, asks to start, resume or kick off ticket work, or describes an ad-hoc change to start on."
---

# JIRA Ticket Kickoff

Bootstraps or resumes a working session around one change. First decide which of three paths applies, then follow it end to end.

## Writing links (applies to everything this skill writes)

Every URL goes out as a Markdown link, `[text](https://full-url)`, never as a bare URL. This covers files (`requirement.md`, notes), Jira descriptions and comments, PR bodies, and messages to the user.

- **Ticket keys are links every time they appear in prose you write**, not only the first time: `[PROJ-1234](https://<ATLASSIAN_SITE>.atlassian.net/browse/PROJ-1234)`. This includes "Cloned from", "Refs", "SRF attachments live on", and any "see also" mention. A plain `IN-3323` in a description is wrong.
- **Other URLs get descriptive text**, for example `[Customer API contract](https://...)`, not "click here" and not the raw address as the text.
- **Exceptions:** a URL inside a code block or inline code that is meant to be copied or run (a `curl` example, a `docker run` line) stays as literal text. When the tool returns or requires HTML (for example a description that came back with `appliedContentFormat: html`), use `<a href="https://...">text</a>` instead, since Markdown would not render there.
- Check before saving or sending: search the text you wrote for `http` and for ticket keys (`[A-Z]+-\d+`), and confirm each one sits inside a link.

## Step 0: Decide the path

- Look for a ticket ID pattern (`[A-Z]+-\d+`, e.g. `PROJ-1234`) in the user's message.
  - Phrased as a **recheck** (e.g. "recheck PROJ-1234", "any requirement updates on PROJ-1234", "did the IN- ticket change", "re-run the requirement check for PROJ-1234") → go straight to **Path D: Recheck requirement only** — skip Step 2 and the full fresh/resume flow entirely.
  - Ticket ID has the **`IN-` prefix** (Initiation board, e.g. `IN-3322`) and it is not a recheck → run **Step 0b: Resolve the IN- ticket to its PROJ- clone** first. It ends with a `PROJ-` key; from then on the whole flow (Step 1 onward) runs against that `PROJ-` key, not the `IN-` one.
  - Otherwise, **found** → go to **Step 1: Fetch the JIRA ticket**, then **Step 2** decides Path A (fresh) vs Path B (resume).
  - **Not found**, and the user is instead describing a change directly (a quick fix, refactor, tuning, or other own-initiative work, however brief) → go straight to **Path C: No ticket**.
- If it's genuinely unclear which of these the user means, ask.
- If the user pastes a description *alongside* a real ticket ID, still fetch JIRA (it stays authoritative) but carry the pasted text forward as extra context for the brainstorming step.
- Repeating a plain "resume PROJ-1234" (no recheck phrasing) re-runs the whole Path A/B flow from scratch every time — the fetch, the branch checkout, the recap. That's harmless (nothing destructive re-triggers — Step 5b already leaves an existing release folder alone) but it's the expensive way to ask "did the requirement change." Use Path D for that instead.

## Step 0b: Resolve an `IN-` ticket to its `PROJ-` clone

Requesters submit an SRF on the Initiation board (`IN`); once approved, the engineer clones it into the `PROJ` board and works from the clone. Do the clone automatically: fetch the `IN-` ticket, reuse an existing `PROJ-` clone if linked, check approval status, search for a duplicate a teammate made, then create the clone, set the assignee, link it back as "clones" and report in one line. Never create a second clone. Follow the full procedure in `references/in-clone.md`, then continue the whole flow against the `PROJ-` key (a fresh clone has no branch, so it is Path A).

## Step 1: Fetch and analyze the JIRA ticket

Call `getJiraIssue` with `cloudId` `"<ATLASSIAN_SITE>.atlassian.net"`, `view: "full"` (the only view that returns `description` and `attachment`; the `fields` array takes only custom-field IDs) and `responseContentFormat: "markdown"`. Extract summary, type, description, acceptance criteria, status, priority and labels, and record attachment metadata (filename, size, date) for the ticket and any linked `IN-` ticket: attachment content cannot be read by this MCP. **Step 1b** then checks `issuelinks` and reconciles any linked `IN-` ticket, and must always end with a visible "found" or "none found" line. Details, including the `*all` re-fetch and the comment limitation: `references/fetch-and-related.md`.

## Step 2: Check whether a branch for this ticket already exists

```powershell
git branch --list "*<TICKET-ID>*"
```

- **Match found** → the ticket is already in progress → **Path B: Resume**. Do not run the dev sync script — the user's branch and commits are the source of truth now, not `dev`.
- **No match** → **Path A: Fresh**.

## Path A: Fresh JIRA kickoff

### Step 3a: Derive branch type and slug

- **fea/ vs fix/ vs refactor/ vs perf/**: from `issuetype` (Bug/Defect → `fix/`; Story/Task/Feature/Improvement → `fea/`). Ask if genuinely ambiguous.
- **Slug**: from the summary — lowercase, non-alphanumeric runs collapsed to single hyphens, trimmed, capped around 40 characters at a word boundary.
- Resulting branch name: `fea/<TICKET-ID>-<slug>`, e.g. `fea/PROJ-1234-add-reject-tracking`.

### Step 4a: Sync the dev branch

Check `git status --porcelain` first. If dirty, stop and ask the user to commit or stash before running the sync script.

Use the counterpart matching the session's actual reported environment (per the global CLAUDE.md's "detect, don't assume" rule) — never assume Windows just because the PowerShell form is listed first:

```powershell
powershell -File "C:\Users\<WINDOWS_USERNAME>\Documents\Repo\cr-misc-function\cr-misc-function\scripts\powershell\git-check-sync-set-dev.ps1" -Force
```

```bash
bash /home/<user>/repo/cr-misc-function/cr-misc-function/scripts/bash/git-check-sync-set-dev.sh --force
```

Run from the target repo's root. The force flag is required since this session can't answer the script's interactive confirmation prompt (`-Force` on the PowerShell script, `--force` on the bash port).

- Exit code `0` — `dev` synced and checked out. Continue.
- Exit code `2` — `dev` has diverged from `master`; script shows the diff and restores the original branch. Stop and show the user the diff summary.
- Anything else — surface the script's error output.

### Step 5a: Create the ticket branch

```powershell
git checkout -b <branch-name> dev
```

### Step 6a: Scaffold the release folder

Create `release/<TICKET-ID>/` with `ddl/`, `data/`, `config/` and `docs/` (`mkdir -p`). Only folders — no `CHANGELOG.md` yet (`/generate-pr-message` creates/updates that later). Write the fetched requirement into `release/<TICKET-ID>/docs/requirement.md`:

```markdown
# <TICKET-ID>: <Summary>

**Type:** <issue type>
**Status:** <status>
**Priority:** <priority>
**JIRA:** [<TICKET-ID>](https://<ATLASSIAN_SITE>.atlassian.net/browse/<TICKET-ID>)

## Description

<description, converted from the markdown response>

## Acceptance Criteria

<extracted list, or "Not explicitly stated in the ticket">

## Related Tickets

<from Step 1b: linked IN- ticket(s) fetched, with a note on whether their content added to / superseded / matched the PROJ- description; other linked tickets listed by key and relationship only. Write every ticket key as a link, `[IN-3322](https://<ATLASSIAN_SITE>.atlassian.net/browse/IN-3322)`. "None linked" if Step 1b found nothing.>

## Attachments

<one line per attachment, per ticket: `<TICKET-ID>: <filename> (<size>, added <date>)`. "None" if a ticket has no attachments. This list is the baseline Path D diffs future rechecks against — a PDF/doc can carry requirement content this skill can't read, so a changed filename, size, or count later is itself the signal, even without knowing what's inside.>
```

### Step 6a-i to 6a-iii: Scratch folder, local Jira folder, reference context

Do these three in order, following `references/scratch-and-context.md`: (i) make sure `scratch/` is gitignored and create `scratch/<TICKET-ID>/`; (ii) create the local `Documents/Work/{Domain}/Jira/{TICKET-ID} - {Jira Title}/docs` folder (base path `/mnt/c/Users/<WINDOWS_USERNAME>/Documents/Work/` on WSL, `C:\Users\<WINDOWS_USERNAME>\Documents\Work\` on Windows; reuse a folder that already starts with the ticket ID, and tell the user where to drop SRF PDFs); (iii) gather reference context: classify the ask as create or update, search `release/`, `sql_scripts/`, `scratch/`, sibling repos and the Jira docs folders, ask for a reference (create) or for the existing artifact when none is found (update), request any missing out-of-repo production object with a `PROVIDE_<name>` placeholder in `scratch/<category>/`, and write `scratch/<TICKET-ID>/CONTEXT.md`. Run (iii) in Path A, in Path B only when `CONTEXT.md` is missing, and in Path C keyed by the slug; never in Path D. Carry the findings into the brainstorming seed.

### Step 7a: Summarize and brainstorm — don't jump to a plan

Present a short summary: what the ticket asks for, the acceptance criteria, anything pulled from a linked `IN-` ticket that changes the picture, and anything ambiguous or worth double-checking against the codebase.

Then invoke `superpowers:brainstorming`, using this summary (plus any pasted extra context from Step 0) as the seed intent. Don't produce an implementation plan yet — that's `superpowers:writing-plans`, later.

## Path B: Resume in-progress JIRA work

### Step 4b: Check out the existing branch

If more than one branch matched in Step 2, ask which one. Otherwise: check `git status --porcelain` first — if there are uncommitted changes that don't belong to the ticket branch, stop and ask before switching. If not already on it, `git checkout <branch-name>`.

Do not touch `dev`, `master`, or run the sync script — the ticket branch is already diverged from `dev` by design.

### Step 5b: Leave the release folder alone

If `release/<TICKET-ID>/` doesn't exist yet, scaffold it and write `requirement.md` as in Step 6a. If it already exists, don't touch it — don't overwrite `requirement.md`, and don't touch anything already dropped into `ddl/`, `data/`, `config/`, or `docs/`.

If `scratch/<TICKET-ID>/CONTEXT.md` doesn't exist, run Step 6a-iii first. If it exists, read it instead of searching again, and mention any listed gaps in the recap.

### Step 6b: Progress recap instead of brainstorming

If `release/<TICKET-ID>/docs/HANDOVER.md` exists (written by `/handover`), show its objects and notes first, so a person taking over the ticket sees where the work lives before the git recap below.

```powershell
git log origin/dev..HEAD --oneline
git diff origin/dev...HEAD --stat
```

Cross-reference the commits/diff against the acceptance criteria from Step 1 (and Step 1b's related-ticket check) — call out what looks addressed, what looks untouched, any mismatch worth flagging. Since work on this ticket may have started before a requirement update landed, re-check any linked `IN-` ticket from Step 1b for changes since — if it's moved on from what `release/<TICKET-ID>/docs/requirement.md` has recorded, flag the drift explicitly rather than assuming the original requirement still holds. Hand the conversation back with a status-oriented question (what's left, blockers, how testing is going) rather than invoking `superpowers:brainstorming` — this is a check-in, not a design discussion, unless the recap surfaces a genuinely new question (a requirement drift like this counts as one).

## Path C: No ticket — ad-hoc change

Quick fixes, refactors, tuning, or other own-initiative changes rarely come with a JIRA ticket or a full spec — often just a line or two pasted into the prompt. Treat the thinness of the spec as the main risk here, not the git mechanics.

### Step 1c: Take the pasted description as the seed

Use whatever the user gave — a sentence, a paragraph, a rough spec — as the starting point. Don't wait for something more formal.

### Step 2c: Ask targeted clarifying questions before anything else

Because there's no ticket to fall back on for missing detail, ask a small number of pointed questions before touching git — not an exhaustive interrogation, just enough to remove the biggest ambiguities:

- What's the scope — which files/areas/services does this touch?
- What's the risk or blast radius — anything that could break if this goes wrong?
- What does "done" look like — how will you know it's finished/correct?
- Anything the description implies but doesn't state (e.g. "tune this query" — tune for what: latency, memory, lock contention)?

Skip any question the pasted description already answers. Fold the answers into the working spec you'll carry forward — this is the "more brainstorming" the thin-spec case needs, done by you before handing off, not deferred.

### Step 3c: Derive branch type and slug

- **Type** — `fea/`, `fix/`, `refactor/`, or `perf/` — from the description and the answers above. Ask directly if it's not obvious (e.g. "is this a fix, a refactor, or perf tuning?").
- **Slug** — derive from the description, but confirm or let the user edit it: there's no authoritative summary field to lean on the way JIRA provides one.
- Resulting branch name: `<type>/<slug>`, e.g. `refactor/repository-cleanup` or `perf/tune-order-query`.
- If you're already on a branch that looks like it's this same change, don't create a duplicate — check with the user before branching.

### Step 4c: Sync the dev branch

Same as Step 4a: dirty-check first, then run the sync script (PowerShell or bash, matching the session's environment) with its force flag from the repo root.

### Step 5c: Create the branch

```powershell
git checkout -b <type>/<slug> dev
```

### Step 6c: Scaffold the release folder, keyed by slug

Create `release/<slug>/` with `ddl/`, `data/`, `config/` and `docs/`.

Write `release/<slug>/docs/spec.md` (not `requirement.md` — there's no JIRA source, so don't imply there is one):

```markdown
# <slug>: <short title>

**Type:** <Feature/Fix/Refactor/Perf>
**Source:** Ad-hoc — no JIRA ticket

## Description

<the pasted description, plus the clarifying answers from Step 2c, written up as the working spec>
```

### Step 6c-ii: Gather reference context

Run Step 6a-iii with `scratch/<slug>/` as the folder (do the `.gitignore` check from Step 6a-i first). The classification can often be read straight from the pasted description; skip the question when it can.

### Step 7c: Brainstorm with the enriched context

Present the working spec (pasted description + your clarifying answers) as a short summary, then invoke `superpowers:brainstorming` with it as the seed — same as Step 7a, just with a spec you helped assemble instead of one JIRA already had written down. Still no implementation plan yet.

## Path D: Recheck requirement only

For "did the requirement move?" when you are already deep into a ticket. It never touches git and never overwrites what is recorded. Needs `release/<TICKET-ID>/docs/requirement.md` (without it, fall back to Step 1 / Path A). Steps: re-fetch live (Step 1 and 1b), diff the description and linked `IN-` ticket against `requirement.md`, **always** diff the attachment list and end with an explicit attachment line, then offer to append a dated `## Requirement Update` section (append only, never edit the original sections). Full procedure: `references/recheck.md`. No branch operations and no brainstorming hand-off.

## Logbook

After the kickoff or resume recap, propose a logbook row for the ticket (`/logbook`:
`status` = `Development` (`Analysis` when the ticket starts in design), `task` from the ticket summary; Path C uses the
slug as `ticket`; `notes` only for a requirement difference or decision worth keeping). Write it after the user's OK. On Path B, update the existing row
instead of adding one. Path D (recheck only) logs nothing.

Also propose the Jira move: `Data Analysis` when the ticket starts in design,
`Data Development` when it is ready to implement. Ask before transitioning, pick the
transition by its target status, and skip when the ticket is already at or past it.

## Pre-completion checklist

- [ ] Path chosen correctly (recheck → D; ticket ID → A or B; no ticket → C); an `IN-` key ran Step 0b first, with at most one clone
- [ ] Ticket data came from the Atlassian MCP (`view: "full"`), nothing invented; Step 1b printed a "found" or "none found" line; attachment metadata recorded, never read
- [ ] Path A: branch check before the dev sync, clean tree before the sync script; Path B: dev/master and existing `release/<TICKET-ID>/` untouched, recap grounded in `git log` and `git diff`
- [ ] Path A/B/C: reference context step ran, `CONTEXT.md` written, nothing overwritten, no secrets copied; Path C asked its clarifying questions before branching and wrote `spec.md`, not `requirement.md`
- [ ] Path D: live re-fetch, attachment list diffed, updates appended only, no git or folder operations
- [ ] Every URL and ticket key written to a file, Jira text or PR body is a Markdown link (see "Writing links")
- [ ] Session ends at a brainstorming discussion (A/C), a check-in (B) or a drift report (D), never at a plan or code change; logbook row proposed after A/B/C and written only after the user's OK
