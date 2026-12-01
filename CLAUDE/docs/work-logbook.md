# Work Logbook (weekly reporting)

The user's tracking of what they did, used for weekly reporting. Master file:
`~/.claude/logbook/logbook.csv`; Windows copy:
`/mnt/c/Users/<WINDOWS_USERNAME>/Documents/Work/Logbook/logbook.csv`. Use the `logbook` skill
(`~/.claude/skills/logbook/`) and its helper; never hand-edit the CSV.

- When a task finishes, or a PR is opened or merged, **propose** a logbook row
  (ticket, one-line outcome-first task, status) and write it after the user's OK.
- One row per ticket per day; the helper upserts, so later status changes update
  the same row.
- Skills that finish a unit of work (`/generate-pr-message`, `jira-ticket-kickoff`,
  `bast-generator`) propose the row themselves at their last step.
- To backfill a period, summarize from git commits, PRs and release docs
  (`release/<TICKET>/CHANGELOG.md`, including its requirement-update and
  decision sections), never from session transcripts (too large, and the
  PR/commit record is more accurate).
- The weekly Confluence tracker page is generated from the CSVs only when asked
  (`/logbook` publish procedure); finished work moves to the archive CSV 7 days after it became Done, and paused tickets go to an On Hold child page.
- The CSVs and `jira-cache.json` are the source of truth; to recheck, run `/logbook check` (CSV vs
  git/PRs vs Jira) and never read the Confluence page back for state.
- `sync` copies to the Windows folder only when the master changed; run it at the
  first logbook touch of a session or when asked, not after every edit.
- The CAB register (`cab-register.csv` in the Windows logbook folder) is read by the helper
  (`logbook.py cab`, `pipeline`, `check`, `week`); the user updates it after each CAB session
  (Monday and Wednesday). It owns the dates, Jira owns the status.
