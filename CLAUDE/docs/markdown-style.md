# Markdown Style

Rules VS Code cannot auto-fix — apply these manually when writing or editing Markdown files:

- **Follow markdownlint formatting when writing Markdown.** Blank lines around headings and lists, no bare URLs (link them, e.g. `[TICKET-1](https://<jira-host>/browse/TICKET-1)`), plus the rules below.
- **Code blocks must always specify a language.** Use ` ```text ` for plain text or output; never leave the opening fence bare (` ``` `).
- **Table separators must have spaces around dashes.** Use `| --- | --- |`, not `|---|---|`.
- **Mermaid diagrams: use `<br/>` for line breaks, not `\n`.** `\n` inside a node or edge label renders as a literal backslash-n in some previewers (confirmed in VS Code's markdown preview) — use `<br/>` instead.
- **Object names and code-related text go in backticks.** Tables, columns, schemas, hosts, databases, workspaces, node and workflow names, paths, file names, cron expressions, commands and SQL keywords are written as inline code, in chat replies and in documents. In Confluence HTML use `<code>…</code>`. Plain words, labels and ticket keys stay plain text. (Added 2026-10-09, a BAST session: the user asked for it, then confirmed the result.)
- **Bahasa BAST and Confluence docs keep technical terms in English.** Translate only the connecting prose and instructions; words such as upload, folder, file, row, key, partition, delimiter, match, reject, delete, apply, promote, notice, alert, warning, mention, Variable, Connection, state, retry, re-run, cumulative list and un-release stay English. SQL and code comments are English. (Added 2026-10-14, a whitelist ops page: the first draft translated everything and the user asked for English technical terms.)
- **A bug fix on an existing BAST is appended, never edited in place.** Leave the old description, DDCL rows and Scenario Test rows exactly as they are. Add a divider row (or divider line in the description cell) labelled `BugFixing YYYYMMDD`, then the new description paragraph, DDCL rows and Scenario Test rows below it. The fix script goes in `release/<TICKET>/ddl/`, not in the prod-state folder, until the ticket is deployed. (Added 2026-11-30: I rewrote the original BAST rows for an `AND` to `OR` view fix and the user asked, "where the change in BAST? ... should not change the old BAST but append new line and row with label divider `BugFixing YYYYMMDD`".)

---
