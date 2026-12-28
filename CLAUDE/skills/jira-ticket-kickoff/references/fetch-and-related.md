# Fetch the ticket and check related tickets (Steps 1 and 1b)

Loaded on demand by the `jira-ticket-kickoff` skill.

Do this before any git decision — the branch slug/type in Path A and the acceptance-criteria comparison in Path B both depend on it.

Call `mcp__plugin_atlassian_atlassian__getJiraIssue` with:
- `cloudId`: `"<ATLASSIAN_SITE>.atlassian.net"` (the site hostname — try this directly first; only fall back to `getAccessibleAtlassianResources` if the call fails)
- `issueIdOrKey`: the ticket ID
- `view`: `"full"` — **not** the `fields` array. Verified 2026-09-28 against the live tool schema: on this tool, `fields` only accepts custom-field IDs (e.g. `"customfield_10010"`), not standard field names — passing `["summary", "description", "issuetype", ...]` there does not fetch what it looks like it would. The `view` levels aren't interchangeable either: `"compact"` (the default) and `"evidence"` both omit `description` and `attachment` entirely — confirmed by direct testing, a live fetch under `view: "evidence"` returned no `description`/`attachment` keys at all, while `issuelinks` was present. Only `view: "full"` reliably returns everything this skill needs.
- `responseContentFormat`: `"markdown"`

The `comment` field this tool returns is a count only (`{"total": N}`), never comment bodies, at any view level — use `listJiraIssueComments` if actual comment text is ever needed (not required by the extraction below).

From the response, extract summary/title, issue type, description, acceptance criteria (parsed out of the description body), status, priority, labels. Everything you claim later must trace back to a field in this response — don't infer requirements that aren't there.

**On attachments — this MCP cannot retrieve or read attachment content, PDF or otherwise.** The `attachment` field only returns metadata: filename, size, and upload date. There's no Atlassian MCP tool here that downloads attachment bytes (the generic `fetch` tool only resolves Jira/Confluence ARIs, not attachment content URLs), and don't try routing an attachment URL through a generic web-fetch tool either — it needs Jira auth that tool won't have, and a failed or blank fetch there is easy to mistake for "nothing's there." Requirement content can live in an attached PDF/doc just as easily as in the description field, so treat attachment metadata as something to track and diff, the same way Step 1b tracks linked tickets: record filename + size + date for every attachment on both the `PROJ-` ticket and any linked `IN-` ticket, and if that list ever changes from what's on file, that's a signal worth surfacing even though the content itself is opaque to you.

### Step 1b: Check related tickets — the requirement may live elsewhere

A ticket assigned to the user (`PROJ-` prefix) is often a slice of a bigger initiative tracked under a different prefix (commonly `IN-`), and the `IN-` ticket is sometimes where the requirement actually gets updated — the `PROJ-` ticket's own description can go stale without anyone editing it. Don't skip this just because the `PROJ-` ticket's description looks complete; the whole risk is that it looks complete but isn't current.

This step must always end with a visible, explicit line of output — either the related tickets found, or a plain statement that none were found. Never let it fall through silently: a silent skip is indistinguishable from "the check ran and found nothing," which is precisely the failure mode this step exists to prevent.

- Look for an `issuelinks` key in the Step 1 response.
  - **Key absent entirely** (not even `"issuelinks": []`) — don't assume this means "no links." It's ambiguous between "genuinely no links" and "the field wasn't returned." This should be rare with `view: "full"` (which has consistently returned `issuelinks` as an array, even empty, in testing) — but if it happens, re-fetch once with `fields: ["*all"]` (a separate, still-supported mechanism on this tool, distinct from `view`) to check for certain before concluding either way, then say explicitly which it was ("no linked tickets" vs. "issuelinks came back empty even with `*all` — worth checking directly in the JIRA UI").
  - **Key present with entries** — read the linked issue keys from it.
  - **Key present but empty (`[]`)** — genuinely no linked tickets; state that plainly and move on.
- For any linked key matching `IN-\d+`, fetch it too via `getJiraIssue` (same `view`/`responseContentFormat` as Step 1).
- Compare its description/comments against the `PROJ-` ticket's description:
  - If the `IN-` ticket has requirement detail the `PROJ-` ticket lacks, or appears to supersede/contradict something in the `PROJ-` ticket, treat the `IN-` ticket as authoritative for that part and **say so explicitly** — don't silently merge the two into one description and don't pick one to discard quietly.
  - If they're consistent, note that alignment briefly rather than staying silent about it.
- Other linked tickets (other `PROJ-`s, "duplicates", "blocks", etc.) — just list the keys/relationship for awareness, don't fetch them, unless the user asks.
- If there are multiple `IN-` links and it's unclear which is the live one, ask the user instead of guessing.
