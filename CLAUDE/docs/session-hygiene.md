# Session Hygiene

How to keep sessions cheap, and when to tell the user to compact or close.

## Practice

- **One session per task** (a ticket or a bug), not per repo and not across repos.
  Each repo has its own `CLAUDE.md`, memory and branch rules. Start a new session
  when the topic changes.
- **Compact manually at a natural pause**, never in the middle of a step. Use a focus
  (`/compact keep <what matters>`). Auto-compact can fire mid-debugging and lose exact
  values. A new session with a specific resume prompt is cheaper than a long compact
  when few turns remain.
- **State lives in files and commits**, not in the chat: decisions and "where I stopped,
  what is next" go in `release/<TICKET>/` (or the scratch note) before a session ends.
- **End of day:** write the stop note, then next day start a new session from the repo
  root with "resume <TICKET>". Use `--continue`/`--resume` only when the chat holds
  something that is not in a file.

## Reminder rule (keep it to one line)

Do not remind on every turn. Remind only at these moments, as one line at the end of the
reply, never a paragraph:

1. **A unit of work just finished**: a commit or push, a PR opened or merged, a check
   passed, or the user said a step is done. Give the **definition of done** as a short
   checklist and ask the user to confirm it: the acceptance criteria met, work committed
   (and pushed or PR'd if asked), loose state written to the ticket folder, logbook row
   and Jira status handled. Mark each item done / not done, with evidence for "done".
   If all are done, say the session can be closed. If not, name what is left.
2. **The topic is about to change** (a new ticket, bug or repo): suggest a new session.
3. **The session looks heavy**: many long tool outputs, a long chat, or earlier details
   getting lost. I cannot see the token count, so say "check `/context`" and suggest a
   compact at the next pause (or a new session) above about 60-70%.

Never close, compact or clear on my own: only suggest. The user decides, and the
confirmation of the definition of done is the user's.

## Session name for `claude --resume`

I cannot rename a session: only the user can, with `/rename <name>`. At the definition-of-done
check (reminder 1) and before the user ends the day, give the exact line to paste, so
`claude --resume` shows the state at a glance:

- `/rename [DONE] <TICKET> <short title>` when every item is confirmed done
- `/rename [OPEN] <TICKET> next: <one next step>` when work remains

Keep it to one short line.

(Added 2026-12-09, a lakehouse repo: the user asked for compact and
close reminders because they cannot always tell when a task is finished.)
