# Review routine

The routine is "lighter reviews". It keeps every finding and cuts review rounds.

## Reviews

- One combined plan review, before anything is built: the `code-reviewer`, and
  the `security-reviewer` when a part is marked `core-builder`, in one round.
  Why: a check before code exists is the cheapest one.
- PR review: the `code-reviewer` always. The `security-reviewer` only when the
  diff touches `{{RISK_PATHS}}`; otherwise its step is `skipped`.
- Reviewers read the ticket and the diff, never the builder's chat. They do not
  reopen decisions the owner made. Why: independence, and one decision maker.
- A plan review is a dated section in the ticket. A PR review is a file,
  `{{REVIEWS_DIR}}YYYY-MM-DD-<code|security|docs>-<topic>.md`, one per reviewer.
  Why: reviewers run side by side and would overwrite one file.
- Code is checked by tools and people that did not write it: CI, linters with
  security rules, dependency audit, secret scan, review. Why: the author's own
  word is not enough.

## Findings

- Severities: `Blocker`, `High`, `Medium`, `Low`. Each finding has an id with
  the reviewer's letter (`C1` code, `S1` security, `T1` tester, `D1` docs).
- Each finding is one line in the ticket with a status line:
  `Status: open`, then `fixed in <commit>`, `question for tech-planner`,
  `question for {{OWNER}}` or `sweep`.
- Blocker and High: fixed in ONE batched pass per PR, all together. Then the
  same reviewer re-checks only the fix diff and the status lines. Why: one
  round instead of many.
- Medium and Low: `Status: sweep`. A later sweep PR fixes all of them together.
  None is dropped.
- Never wave a finding off as "won't happen", "not in the script" or "nit".
  Fix it, or bring it to the owner as a question with a recommendation. Why:
  real users go off-script, and real bugs were found there.
- Fix the same pattern in sibling code and screens. Why: a bug is often one
  copy of a pattern.
- Every bug fix adds a test that would have caught it.
- Escapes (bugs found after a merge that a review should have caught) are
  logged and checked at the KPI review.

## Findings lists from real use

When the owner collects many findings (from a test week, a walk-through):

1. Note them first; do not fix one by one.
2. Before any fix starts, review the whole list with the owner: merge,
   improve, drop. Why: a later finding must not revert an earlier fix.
3. Build them as batches.

The same holds for new UX ideas: note them, then build them as one batch, and
say so before starting.

## Proof of done

The owner may ask for proof before accepting any task. The PR states its level
and why.

| Level | When | Proof |
| --- | --- | --- |
| None | Docs, wording, no screen change | Tests and CI only |
| Light | Any screen or flow change | A reusable browser walk script at phone size: open and close the keyboard, the phone Back button, reload, two roles. Screenshots in the PR. A "not checked" list. |
| Full | `{{RISK_PATHS}}` | Light walk, plus for each role an allowed test AND a must-not-see test, migration up and down on a copy of dev data, real API calls as 2+ roles with results pasted, before and after numbers for changed counts |

Why: claims of "done" missed phone keyboard, Back button and access defaults.
A script costs no AI tokens to run; Claude checks the screenshots and writes
what it did not check.

Before asking for a review, re-read the PR end to end: stale text, questions
already decided but still open, "pending" notes that are done.
