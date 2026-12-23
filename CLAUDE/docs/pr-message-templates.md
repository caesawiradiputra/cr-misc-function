# PR message and changelog templates

Used by `/generate-pr-message` (Phases 3 and 4). Read this file before writing the changelog or the PR messages.

### CHANGELOG.md (per ticket, appendable — newest entry first)

The file has a **stable header** (ticket-level, written once) followed by one **version section per release**. Re-running the command adds or updates a version section without disturbing the header or older entries.

`{jira-site}` is the Atlassian site name of the user's Jira. Resolve it at run time, don't guess:
1. Copy it from the `**JIRA:**` link in another `release/*/CHANGELOG.md` in the same repo.
2. If there are none, use the site returned by the Atlassian connector's `getAccessibleAtlassianResources`.
3. If neither is available, ask the user.

Never leave the literal `{jira-site}` in the output.

```markdown
# Changelog — {Ticket-ID}: {Brief Title}

**Ticket:** {Ticket-ID}
**Branch:** {branch-name}
**JIRA:** https://{jira-site}.atlassian.net/browse/{Ticket-ID}

All notable changes for this ticket are documented here. Newest entry on top.

---

## [{version}] — YYYY-MM-DD

**Type:** {Feature/Fix/Refactor/Perf}

### 📝 Summary
[2-3 paragraphs describing the technical code changes — NOT business requirements.]

### 🎯 Objectives
[Derived from actual code changes only.]
- Objective 1

### 📋 Changes Made
**Files Modified**
- `path/to/file.py` — Description of change (from diff)

**Key Implementations**
1. **Name** (`path`): what was added/modified in the code

### 📂 Release Artifacts
[Files added under the ticket folder. Omit any empty group.]
- **DDL:** `ddl/001_add_column.sql` — short description
- **Data:** `data/backfill.sql` — short description
- **Config:** `config/feature_flag.yaml` — short description
- **Docs:** `docs/requirement.pdf`, `docs/design.md`

### 🧪 Testing Performed
[Include ONLY if test files are in the diff or explicitly requested.]

### 💥 Breaking Changes
[List, or "None". Include schema/migration impact from `ddl/` here.]

### 📦 Dependencies
[Added/updated with reason, or "No new dependencies".]

### 🔍 Code Review Notes
- Note for reviewers

---

## [{previous-version}] — YYYY-MM-DD
[earlier entry preserved as-is …]

---

**Author:** {Name}
**Reviewed By:** [To be filled after review]
```

- Use `[Unreleased]` as the version heading when no version was provided. When a version is later supplied, rename that heading to `[X.Y.Z] — YYYY-MM-DD`.
- The trailing **Author / Reviewed By** block stays at the bottom of the file (ticket-level), not per entry.

### PR Message 1 — Feature/Fix → Dev (keep under 25 lines)

Title: `[{Type}] {Ticket-ID}: {Brief description}`

```markdown
## 🎯 Overview
[1-2 sentences — only if user provided a description, else describe code changes from diff.]

## 📋 Changes
- Change 1 (from diff)
- Change 2 (from diff)

## 🧪 Testing
- [ ] Items only if test files in diff

## 🚀 Deployment Steps
[Only if ticket folder has ddl/data/config artifacts; else omit this section.]
- [ ] Run `ddl/001_add_column.sql` on target DB
- [ ] Run `data/backfill.sql` after schema migration
- [ ] Apply `config/feature_flag.yaml`

## 📝 Notes
- Important reviewer notes

## 📚 Documentation
See `release/<TICKET-ID>/CHANGELOG.md`

---
**Refs:** {Ticket-ID}
**Type:** {Type}
```

### PR Message 2 — Dev → Master (short; keep under 20 lines)

Title: `Release {version}: {Brief summary}` (or `Promote {Ticket-ID} to production` if no version)

```markdown
## 🚀 Production Release {version}

Promotes the following staging-tested change to production.

## 📋 Included
- **{Ticket-ID}**: {Brief description} — [{Type}]

## ✅ Staging Validation
- [x] Validated in dev (staging / pre-prod)
- [x] Integration tests passed

## 🚀 Production Deployment Steps
[Only if ticket folder has ddl/data/config artifacts; else omit this section.]
- [ ] Run `ddl/...` on production DB
- [ ] Run `data/...` script
- [ ] Apply `config/...`

## 📚 Documentation
- `release/<TICKET-ID>/CHANGELOG.md`

---
**Refs:** {Ticket-ID}
**Release Type:** {Major/Minor/Patch}
```
