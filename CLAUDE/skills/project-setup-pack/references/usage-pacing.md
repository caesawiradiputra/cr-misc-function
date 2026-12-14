# Usage pacing and token saving

Claude cannot read the usage meter. The owner can. So Claude asks.

## Ask before heavy work

- Before a heavy job (`{{HEAVY_JOB}}`: a full batch, a long test walk, a step of
  four or more agent runs), ask the owner for the usage % of the current
  `{{WINDOW_HOURS}}`-hour window AND the weekly %. Ask even after "go ahead".
  Why: the go-ahead was given without the numbers.
- When the top model has its own weekly limit, ask for that % too before each
  job on it.

## The short window

- Heavy work only if usage so far is at most `{{SPARE_PER_HOUR}}`% times the
  hours gone in the window. In the last hour, go ahead. The owner can override.
  Why: it keeps spare for each hour left.

## The week

- Day-job reserve: keep `{{DAY_RESERVE}}`% of the weekly limit free for each
  working day left before `{{WEEKLY_RESET}}`. The project ceiling is
  100% minus that. Example with 5% and a Friday reset: about 75% over the
  weekend, 80% after Monday, 85% after Tuesday. Why: the day job must not run
  out.
- Top model pacing: use about `{{TOP_MODEL_DAILY}}`% of its weekly limit per day,
  on an even line from the reset. Ahead of the line: plans move to
  `{{LEAN_MODEL}}`, the top model only reviews or waits. Behind the line: the top
  model may design large new work.
- Use it up: after the last working day ends, the reserve is no longer needed
  until the reset. Keep work queued for that window. Why: an unused limit is
  lost at the reset.
- Filler job: when no planned work fits the last window, run a cheap filler
  (for example a blind UI test: a fresh `{{BUILD_MODEL}}` session gets goals,
  not steps, per user role, and writes what it expected at each step; every
  stuck point is a finding).

## When the limit is near

- Stop heavy work. Only save notes: branch, what is done, what is left. Reply
  briefly. Why: nothing is lost in the middle of a step.

## Saving tokens

1. Reviews and fixes happen on the local branch, before the PR opens. Push once
   when ready. Why: each push runs CI and wakes reviewers.
2. Lighter reviews (see `review-routine.md`): one combined plan review, one
   batched fix pass, a re-check of the fix diff only.
3. Re-reviews read only the fix diff and the finding status lines.
4. Ask about cost before a large read (long logs, transcripts, big exports).
   Prefer the repo, git history and PRs.
5. Keep always-loaded text short. `CLAUDE.md` points to rules files; a session
   reads a start page, then only the pages its task needs.
6. Keep files under `{{FILE_SIZE_SOFT}}` lines. Why: smaller files cost fewer
   tokens to read and to review.
7. Scaffolds and recipes: a command writes the files a new module, screen or
   migration needs; a recipe page says the steps. Why: builders follow a recipe
   instead of reading the code to find the pattern.
8. Related fixes go on the one open PR. Why: each PR has a fixed review cost.
9. Pick the cheapest route that fits (see `agents.md`, "Routes").
10. Re-run only failing tests while fixing. Run the whole suite again only at
    the end.
