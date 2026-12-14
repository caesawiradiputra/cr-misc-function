# <Topic>: plan

Date: YYYY-MM-DD · Branch: `<prefix>/<topic>` (from `{{STAGING_BRANCH}}` `<sha>`) ·
Route: <small fix | batch | docs-only | ...> · Mode: <normal | lean> ·
Created by: <agent (model)>

Copy this file to `{{PLANS_DIR}}YYYY-MM-DD-<topic>.md`. The first agent of the
route fills it. Every later agent reads it in full first and appends its own
dated section at the end. Never rewrite the file or another agent's section. A
small fix needs only Summary, Parts and one build line (about 1 to 3 KB); a
batch about 10 to 30 KB.

## Summary

- Goal, in one or two lines.
- What changes, and what does not (no migration, no screen, no string...).
- Agents that run, and which are skipped, with the reason.
- Proof of done level (none, light, full) and why.
- What was read, and what could not be read or run.

## Questions for {{OWNER}}

Questions that change scope, money or data, each with a recommendation. Mark
an answered one with the date. Write `None` if empty.

## Rules

The rules this change must keep, one line each with its source.

## Parts

Numbered, in build order. For each: the files, the check that proves it, and
the agent that builds it (`builder`, `core-builder`, `writer`).

## Risks

What could go wrong, and the test or check that would catch it.

## Questions

Open questions from builders and testers: who asked, the question, the answer.
One round only; if still disputed, it goes to {{OWNER}}.

## Sections added by each agent

One dated section per agent run, appended below:

```text
## <Role>: <agent> (<model>), YYYY-MM-DD
What was done, files changed, checks run and their result.

- <Letter><number> (Blocker | High | Medium | Low): <title>
  Status: open
```

A tester's finding is a heading and a few lines:

```text
### T<number>: <title> (Blocker | High | Medium | Low)
Where, what was seen, what was expected.
Status: open
```

Whoever handles a finding replaces `Status: open` with `fixed in <commit>`,
`question for tech-planner`, `question for {{OWNER}}`, or `sweep` (Medium and
Low wait for a sweep PR). A re-review reads only those lines.
