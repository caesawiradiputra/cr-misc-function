# Changelog — project-setup-pack: general project setup pack skill

**Ticket:** none (own-initiative tooling change, keyed by slug)
**Branch:** chore/project-setup-pack

All notable changes for this change are documented here. Newest entry on top.

---

## [Unreleased] — 2026-12-11

**Type:** Chore

### 📝 Summary

Adds the `project-setup-pack` Claude Code skill to the `CLAUDE/` template. It
collects the working practices proven on one product build (about 80 pull
requests with build agents) into a general pack that any project can adopt and
customize: build agents and the model split, usage pacing and token saving, the
"lighter reviews" routine and proof of done levels, code conventions, branch
flow, commits, changelog and versions, CI minutes, decisions with their reason,
memory upkeep, and Simplified Technical English. Every project-specific value
is a placeholder; product, client and people names are left out.

### 🎯 Objectives

- Start every new project with the same proven setup instead of rebuilding it.
- Keep each rule's reason, so a later session does not drop it by mistake.
- Let each project choose its own values (models, limits, branches, stack) and
  leave out the parts that do not fit.

### 📋 Changes Made

**Files Added**

- `CLAUDE/skills/project-setup-pack/SKILL.md` — what is in the pack, how to
  apply it to a project, how to check a project
- `CLAUDE/skills/project-setup-pack/references/customize.md` — every
  placeholder, example values, setup questions, size of the setup
- `CLAUDE/skills/project-setup-pack/references/agents.md` — roles, model
  split, routes, lean mode, ticket file, "Who did what", run log and KPIs
- `CLAUDE/skills/project-setup-pack/references/usage-pacing.md` — window and
  weekly pacing, day-job reserve, use-it-up window, token saving
- `CLAUDE/skills/project-setup-pack/references/review-routine.md` — lighter
  reviews, findings and severities, findings lists, proof of done levels
- `CLAUDE/skills/project-setup-pack/references/code-conventions.md` — names,
  typing, plain rules and thin routes, configuration before forks
- `CLAUDE/skills/project-setup-pack/references/git-and-release.md` — branch
  flow, PRs, commits, changelog, versions, rollback, CI minutes
- `CLAUDE/skills/project-setup-pack/references/docs-and-memory.md` —
  decisions with why, status words, knowledge bundle, memory upkeep
- `CLAUDE/skills/project-setup-pack/references/writing-style.md` —
  Simplified Technical English and the word check
- `CLAUDE/skills/project-setup-pack/assets/` — `CLAUDE.md` section, ten agent
  files, ticket template, PR template, agent usage log

**Files Modified**

- `CLAUDE/README.md` — adds the `project-setup-pack` row to the skills table
- `README.md` — names the skill in the AI tooling table; docs version line date
- `CLAUDE.md` — docs version line date

### 🧪 Testing

- Docs only, no code. Checked: every placeholder used is defined in
  `references/customize.md`; no product, client or people names in the pack.
