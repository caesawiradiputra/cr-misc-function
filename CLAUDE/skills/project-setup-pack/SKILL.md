---
name: project-setup-pack
description: Set up a project with the proven working practices (build agents and model split, usage pacing and token saving, review routine, proof of done, code conventions, branch flow, commits and releases, decisions, memory, plain writing), customized to that project. Use when the user asks to "set up a project the way we work", "apply our practices", "add the agent setup", "add the review routine", "add token saving or usage pacing", or starts a new repo from this template. Also use to check which practices a project already has.
---

# Project setup pack

A general, project-neutral set of working practices for Claude Code projects.
They come from a real product build (about 80 pull requests with build agents),
with every project-only detail taken out. Every value that differs per project
is a placeholder such as `{{PLAN_MODEL}}`.

The pack is a starting point. Customize it. Leave out what does not fit, and
say why.

## What is in the pack

| File | Topic |
| --- | --- |
| `references/customize.md` | Every placeholder, an example value, and how to choose it. Read first. |
| `references/agents.md` | Agent roles, model split, routes, lean mode, ticket file, "Who did what", run log |
| `references/usage-pacing.md` | Usage % before heavy jobs, window and weekly pacing, reserve, use-it-up window, notes-only mode |
| `references/review-routine.md` | Lighter reviews, severities, never wave a finding off, sweep PRs, proof of done levels |
| `references/code-conventions.md` | Key and env var names, typing, docstrings, plain rules and thin routes, file size, configuration before forks |
| `references/git-and-release.md` | Branch flow, PR rules, commits, changelog, version numbers, rollback, CI minutes |
| `references/docs-and-memory.md` | Decisions with their reason, status words, knowledge bundle, sweep after a correction, memory upkeep |
| `references/writing-style.md` | Simplified Technical English, the word check, how to answer the owner |
| `assets/claude-md-section.md` | The section to paste into the project's `CLAUDE.md` |
| `assets/agents/*.md` | One agent file per role, for `.claude/agents/` |
| `assets/ticket-template.md` | The ticket file, one per PR |
| `assets/pr-template.md` | The PR body |
| `assets/agent-usage-log.md` | The run log and KPI table |

## How to apply it to a project

1. Read `references/customize.md`.
2. Look at the project first: `CLAUDE.md`, `README.md`, branches
   (`git fetch`, then `git branch -a`), CI files, `.claude/`. Write down what
   the project already does. The project's own rule wins over the pack.
3. Ask the owner the setup questions in `references/customize.md`, section
   "Setup questions". Ask them in one message. Give your recommended answer
   for each one.
4. Fill in the placeholders. Keep one table of the chosen values at the top of
   the new rules file, so a later session can see them.
5. Write the files, on a work branch:
   1. The section from `assets/claude-md-section.md` into `CLAUDE.md`. Keep
      `CLAUDE.md` short. Put long rules in rules files and point to them.
   2. The agent files that the project needs into `.claude/agents/`. A small
      project can start with four: planner, builder, reviewer, tester.
   3. The ticket template and the PR template.
   4. The rules files: copy the references that apply into the project's
      docs folder (for example `docs/rules/`), with the values filled in.
   5. The usage log, where the owner wants it.
6. List what you left out and why, in the PR body.
7. Save the chosen values and any owner decision to project memory (see
   `references/docs-and-memory.md`, "Memory upkeep").

## How to check a project

When the user asks "which practices does this project have", go through the
reference files. For each practice, say one of: in place, partly (what is
missing), not in place, or not wanted (and why). Recommend the next one to add.

## Rules for using this pack

- Every rule in the references has a "Why". Keep the why when you copy a rule.
  A rule without a reason gets dropped later by mistake.
- Do not copy a value from the examples without asking. The examples are from
  one project.
- When the project already has a different rule (another branch flow, another
  commit format), keep the project's rule and note the difference.
- Agent files and rules files are text that every session reads. Keep them
  short. Long detail goes into files that are read only when needed.
